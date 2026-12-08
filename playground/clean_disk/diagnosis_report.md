# Comprehensive Disk Space Diagnosis Report
Generated on: Tue Dec  8 07:09:59 AM -03 2026
Target: System `/` and `/home/stangler` (Excluding: `/home/stangler/gamer_d`)

## 1. Partition Disk Usage
```text
Filesystem      Size  Used Avail Use% Mounted on
/dev/nvme0n1p2  116G   92G   19G  84% /
/dev/sda2        98G   76G   18G  82% /mnt/linux_d
/dev/sda1       832G  798G   34G  96% /mnt/gamer_d
```

## 2. Swapfile Memory Allocation
- `/swap.img` file size: **32.00 GB**
```text
NAME      TYPE SIZE USED PRIO
/swap.img file  32G 9.6G   -1
```
> [!WARNING]
> `/swap.img` is currently allocating **32.00 GB** on the root SSD.
> For a 116 GB root drive, this consumes ~28% of total storage. Reducing or moving swap can free 16-24 GB.


## 3. Temporary Media Artifacts in `/tmp`
**Total space trapped in `/tmp`:** **0.00 B**

_No large temporary media files found in `/tmp`._

## 4. Inactive Snap Package Revisions (`/var/lib/snapd/snaps`)
**Reclaimable space from disabled snap revisions:** **1.09 GB**

- `core22_3129.snap` (disabled): **74.04 MB**
- `core24_2124.snap` (disabled): **66.79 MB**
- `core26_750.snap` (disabled): **60.69 MB**
- `firefox_9171.snap` (disabled): **285.04 MB**
- `gnome-46-2404_177.snap` (disabled): **616.03 MB**
- `lxqt-support-core24_19.snap` (disabled): **4.32 MB**
- `snap-store_1509.snap` (disabled): **11.87 MB**

## 5. System Level Caches
- **Systemd Journal (`/var/log/journal`)**: **952.00 MB**
- **APT Package Cache (`/var/cache/apt/archives`)**: **307.59 MB**
- **Flatpak Runtimes (`/var/lib/flatpak`)**: **1.05 GB**

## 6. User Profile & Development Caches
- **Google Chrome Cache** (`/home/stangler/.cache/google-chrome`): **951.91 KB**
- **Antigravity Conversations** (`/home/stangler/.gemini/antigravity/conversations`): **4.11 GB**
- **Antigravity IDE Conversations** (`/home/stangler/.gemini/antigravity-ide/conversations`): **3.20 GB**
- **Antigravity IDE Browser Recordings** (`/home/stangler/.gemini/antigravity-ide/browser_recordings`): **0.00 B**
- **Antigravity Browser Profile** (`/home/stangler/.gemini/antigravity-browser-profile`): **1.15 GB**
- **NPM Cache** (`/home/stangler/.npm`): _Not Found_
- **UV Cache** (`/home/stangler/.local/share/uv`): **201.22 MB**
- **Hugging Face Cache** (`/home/stangler/.cache/huggingface`): _Not Found_
- **Whisper Cache** (`/home/stangler/.cache/whisper`): _Not Found_
- **Steam Data & Shaders** (`/home/stangler/.local/share/Steam`): **8.84 GB**
- **Standard ~/.cache Folder** (`/home/stangler/.cache`): **605.22 MB**

## 7. Top 12 Largest Home Subdirectories (excluding gamer_d)
- `.local`: **11.21 GB**
- `.gemini`: **11.20 GB**
- `.config`: **7.60 GB**
- `.vscode`: **1.60 GB**
- `.antigravity`: **1.01 GB**
- `.antigravity-ide`: **1023.79 MB**
- `.hermes`: **792.88 MB**
- `.cache`: **605.22 MB**
- `.isb-ai-chrome-profile`: **420.72 MB**
- `.nvm`: **368.09 MB**
- `snap`: **328.10 MB**
- `Pictures`: **171.09 MB**

## 8. Ollama Models
- **Linux_D Ollama Models** (`/mnt/linux_d/ollama/models`): **58.78 GB**
- **Home Ollama Models** (`/home/stangler/.ollama/models`): **0.00 B**
- **Gamer_D Legacy Ollama** (`/mnt/gamer_d/ollama`): **3.07 GB**

```text
NAME                           ID              SIZE      MODIFIED     
qwen2.5:latest                 845dbda0ea48    4.7 GB    4 months ago    
gemma4:latest                  c6eb396dbd59    9.6 GB    4 months ago    
gemma4:12b                     4eb23ef187e2    7.6 GB    5 months ago    
qwen2.5-coder:7b               dae161e27b0e    4.7 GB    5 months ago    
llama3.1:8b-instruct-q4_K_M    46e0c10c039e    4.9 GB    5 months ago    
medgemma:latest                9fe4e9a6c9bd    3.3 GB    6 months ago    
qwen2.5:7b                     845dbda0ea48    4.7 GB    6 months ago    
phi3:mini                      4f2222927938    2.2 GB    7 months ago    
qwen3.5:4b                     2a654d98e6fb    3.4 GB    7 months ago    
gemma4:e4b                     c6eb396dbd59    9.6 GB    7 months ago    
llama3:latest                  365c0bd3c000    4.7 GB    7 months ago    
gemma3:270m                    e7d36fb2c3b3    291 MB    7 months ago    
deepseek-r1:7b                 755ced02ce7b    4.7 GB    7 months ago    
nomic-embed-text:latest        0a109f422b47    274 MB    7 months ago    
gemma3:4b-it-qat               d01ad0579247    4.0 GB    7 months ago    
gemma4:e2b                     7fbdbf8f5e45    7.2 GB    7 months ago    
gemma:2b                       b50d6c999e59    1.7 GB    7 months ago
```

## 9. Linux_D Partition (`/mnt/linux_d`)
- **Ollama Models** (`/mnt/linux_d/ollama`): **58.78 GB**
- **Steam Library** (`/mnt/linux_d/SteamLibrary`): **69.00 B**
- **Trash** (`/mnt/linux_d/.Trash-1000`): **858.00 B**

## 10. Gamer_D Partition (`/mnt/gamer_d`)
### Safe Cache & Duplicate Targets
- **Legacy Ollama (duplicate)** (`/mnt/gamer_d/ollama`): **3.07 GB**
- **VS Code Server** (`/mnt/gamer_d/.vscode-server`): _Timed out (>15s)_
- **HuggingFace Cache** (`/mnt/gamer_d/huggingface`): **726.42 MB**
- **Playwright Browsers** (`/mnt/gamer_d/ms-playwright`): **601.00 B**
- **Trash** (`/mnt/gamer_d/.Trash-1000`): _Timed out (>15s)_

### Legacy / Heavy Folders (Manual Review)
- **Windows Image Backup** (`/mnt/gamer_d/WindowsImageBackup`): **65.99 GB**
- **Windows Program Files** (`/mnt/gamer_d/Program Files`): _Timed out (>20s)_
- **Steam Library** (`/mnt/gamer_d/SteamLibrary`): _Timed out (>20s)_
- **Oculus** (`/mnt/gamer_d/Oculus`): _Timed out (>20s)_
- **Drivers** (`/mnt/gamer_d/Drivers`): **2.56 GB**
