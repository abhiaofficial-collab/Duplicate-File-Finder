import os
import hashlib
import shutil
from datetime import datetime

class DuplicateFileFinder:
    def __init__(self, target_directory):
        self.target_directory = target_directory
        self.files_indexed = {}  # Format: {md5_hash: [list_of_file_paths]}
        self.total_scanned = 0
        self.total_duplicates = 0
        self.bytes_saved = 0

    def calculate_md5(self, file_path):
        """Streams a file in 4096-byte chunks to safely calculate its MD5 hash."""
        hash_md5 = hashlib.md5()
        try:
            with open(file_path, "rb") as f:
                # Process in optimized 4096-byte chunks to protect RAM
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except (PermissionError, FileNotFoundError):
            # Safe fail-safe for restricted system files
            return None

    def scan_directory(self):
        """Recursively traverses directories to find identical file contents."""
        print(f"\n[+] Starting scan in: {self.target_directory}")
        
        if not os.path.exists(self.target_directory):
            print("[-] Error: The specified directory path does not exist.")
            return

        for root, _, files in os.walk(self.target_directory):
            for filename in files:
                file_path = os.path.join(root, filename)
                self.total_scanned += 1
                
                file_hash = self.calculate_md5(file_path)
                if file_hash:
                    if file_hash not in self.files_indexed:
                        self.files_indexed[file_hash] = []
                    self.files_indexed[file_hash].append(file_path)

    def process_duplicates(self, simulation_mode=True):
        """Displays matches and either simulates or executes cleanup/quarantine."""
        print("\n--- SCAN RESULTS ---")
        self.total_duplicates = 0
        self.bytes_saved = 0

        for file_hash, paths in self.files_indexed.items():
            if len(paths) > 1:
                # The first file is kept as the original; others are duplicates
                original = paths[0]
                duplicates = paths[1:]
                
                print(f"\n[Match Found] Hash: {file_hash}")
                print(f"  Original: {original}")
                
                for dup in duplicates:
                    self.total_duplicates += 1
                    try:
                        file_size = os.path.getsize(dup)
                        self.bytes_saved += file_size
                        print(f"  Duplicate: {dup} ({file_size / (1024*1024):.2f} MB)")
                        
                        if not simulation_mode:
                            # Permanent deletion mode
                            os.remove(dup)
                    except Exception as e:
                        print(f"  [-] Error handling {dup}: {e}")

        # Summary Generation
        mb_saved = self.bytes_saved / (1024 * 1024)
        print("\n" + "="*40)
        print(f" ANALYTICS REPORT ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')})")
        print("="*40)
        print(f" Total Files Scanned: {self.total_scanned}")
        print(f" Duplicate Files Found: {self.total_duplicates}")
        if simulation_mode:
            print(f" Potential Reclaimable Space: {mb_saved:.2f} MB (Simulation Mode)")
        else:
            print(f" Total Space Successfully Reclaimed: {mb_saved:.2f} MB")
        print("="*40)

# Terminal Engine Interface
if __name__ == "__main__":
    print("=== Duplicate File Finder and Remover ===")
    path_to_scan = input("Enter the target directory path to scan: ").strip()
    
    mode_input = input("Choose mode - Enter 'S' for Simulation/Preview or 'D' for Live Delete: ").strip().upper()
    is_simulation = False if mode_input == 'D' else True
    
    if is_simulation:
        print("[!] Running in Safe Simulation Mode. No files will be harmed.")
    else:
        print("[!] Warning: Running in Live Deletion Mode!")

    finder = DuplicateFileFinder(path_to_scan)
    finder.scan_directory()
    finder.process_duplicates(simulation_mode=is_simulation)