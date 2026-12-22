Source: XFS Filesystem - Linux Kernel Internals
URL: https://kernel-internals.org/filesystems/xfs/
XFS - Linux Kernel Internals
:root{--md-text-font:"Roboto";--md-code-font:"Roboto Mono"}
__md_scope=new URL("../..",location),__md_hash=e=>[...e].reduce(((e,_)=>(e<<5)-e+_.charCodeAt(0)),0),__md_get=(e,_=localStorage,t=__md_scope)=>JSON.parse(_.getItem(t.pathname+"."+e)),__md_set=(e,_,t=localStorage,a=__md_scope)=>{try{t.setItem(a.pathname+"."+e,JSON.stringify(_))}catch(e){}}
Skip to content
Linux Kernel Internals
XFS
var palette=__md_get("__palette");if(palette&&palette.color){if("(prefers-color-scheme)"===palette.color.media){var media=matchMedia("(prefers-color-scheme: light)"),input=document.querySelector(media.matches?"[data-md-color-media='(prefers-color-scheme: light)']":"[data-md-color-media='(prefers-color-scheme: dark)']");palette.color.media=input.getAttribute("data-md-color-media"),palette.color.scheme=input.getAttribute("data-md-color-scheme"),palette.color.primary=input.getAttribute("data-md-color-primary"),palette.color.accent=input.getAttribute("data-md-color-accent")}for(var[key,value]of Object.entries(palette.color))document.body.setAttribute("data-md-color-"+key,value)}
Initializing search
Home
Foundations
Memory
Scheduling & Concurrency
Storage & I/O
Devices & Drivers
Networking & BPF
Isolation & Security
Observability
What's New
About
Linux Kernel Internals
Home
Foundations
Foundations
Foundations
Background
Background
Linux Evolution
Hardware Evolution
Kernel Internals
Kernel Internals
printk and Kernel Logging
Early Boot and start_kernel()
Kernel Boot Parameters
Kernel Panic and Oops
Module Init and Initcalls
War Stories
Architecture
Architecture
ARM64
```
ARM64
* [Boot Sequence](../../arch/arm64/boot/)
* [Exception Model](../../arch/arm64/exception-model/)
* [Memory Model](../../arch/arm64/memory-model/)
* [Page Tables](../../arch/arm64/page-tables/)
* [Syscall Entry](../../arch/arm64/syscall-entry/)
* [CPU Features and Alternatives](../../arch/arm64/cpu-features/)
* [Spectre and Meltdown](../../arch/arm64/spectre-meltdown/)
* [War Stories](../../arch/arm64/war-stories/)
```
x86
```
x86
* [Boot Sequence](../../arch/x86/boot/)
* [Page Tables](../../arch/x86/page-tables/)
* [Syscall Entry](../../arch/x86/syscall-entry/)
* [Exception and Interrupt Handling](../../arch/x86/exceptions/)
* [CPU Features and Alternatives](../../arch/x86/cpu-features/)
* [Spectre and Meltdown](../../arch/x86/spectre-meltdown/)
* [War Stories](../../arch/x86/war-stories/)
```
System Calls
System Calls
Syscall Entry Path
SYSCALL_DEFINE and Dispatch
Adding a New Syscall
32-bit Compat Syscalls
ptrace and Syscall Interception
vDSO and Virtual System Calls
Syscall Auditing
Syscall Restart Mechanisms
War Stories
Time
Time
Timekeeping and Clocksources
Clocksource and Clockevent Drivers
hrtimers
POSIX Timers and timerfd
The Timer Wheel
NTP and Clock Discipline
Time Namespaces
War Stories
Kernel Modules
Kernel Modules
Writing and Loading Modules
Parameters, Symbols, and Kconfig
Module Signing
Kbuild Build System
Module Loading Internals
Dynamic Debug
War Stories
Memory
Memory
Memory
Memory Management
Memory Management
Overview
Fundamentals
Fundamentals
Page Allocator
kmalloc (SLUB)
SLUB Allocator Internals
vmalloc
NUMA
NUMA Advanced
```
NUMA Advanced
* [Distance Metrics](../../mm/numa-distance/)
* [Zonelist & Fallback](../../mm/numa-zonelist/)
* [NUMA & Reclaim](../../mm/numa-reclaim/)
* [Memory Hotplug](../../mm/memory-hotplug/)
```
Address Translation
```
Address Translation
* [Page Tables](../../mm/page-tables/)
* [Kernel Address Space](../../mm/kernel-address-space/)
* [Physical Memory Model](../../mm/memory-model/)
* [Process Address Space](../../mm/mmap/)
* [Page Fault Handler](../../mm/page-fault/)
* [vDSO: Fast Syscalls Without the Kernel](../../mm/vdso/)
```
Caching & Reclaim
```
Caching & Reclaim
* [Page Cache](../../mm/page-cache/)
* [Page Reclaim](../../mm/reclaim/)
* [MGLRU](../../mm/mglru/)
* [Reclaim Throttling](../../mm/reclaim-throttling/)
* [Zone Reclaim Policy](../../mm/zone-reclaim/)
* [Shrinker API](../../mm/shrinker/)
* [DAMON](../../mm/damon/)
* [Swap](../../mm/swap/)
* [zswap](../../mm/zswap/)
```
Advanced
```
Advanced
* [Memory Cgroups](../../mm/memcg/)
* [Transparent Huge Pages](../../mm/thp/)
* [Multi-Size THP](../../mm/mthp/)
* [Compaction](../../mm/compaction/)
* [KSM](../../mm/ksm/)
* [Folio Abstraction](../../mm/folio/)
* [Maple Tree (VMA Data Structure)](../../mm/maple-tree/)
* [Per-VMA Locks](../../mm/per-vma-locks/)
* [RCU in Memory Management](../../mm/rcu-mm/)
* [TLB Optimization](../../mm/tlb-optimization/)
* [CXL Memory Tiering](../../mm/cxl-memory-tiering/)
* [Memory Tiering](../../mm/memory-tiering/)
* [HMM (Heterogeneous Memory Management)](../../mm/hmm/)
* [userfaultfd](../../mm/userfaultfd/)
* [Page Table Walking API](../../mm/page-walk/)
* [GUP: Getting User Pages](../../mm/gup/)
* [vrealloc](../../mm/vrealloc/)
```
Memory Cgroups
```
Memory Cgroups
* [Container Memory Limits](../../mm/container-memory-limits/)
* [memory.stat Reference](../../mm/memory-stat/)
* [Cgroup Hierarchy](../../mm/memcg-hierarchy/)
* [Cgroup OOM](../../mm/memcg-oom/)
* [Cgroup Swap Accounting](../../mm/memcg-swap/)
```
Lifecycle
```
Lifecycle
* [Life of a malloc](../../mm/life-of-malloc/)
* [Life of a page](../../mm/life-of-page/)
* [What happens when you fork](../../mm/fork/)
* [What happens during exec()](../../mm/exec/)
* [Running out of memory](../../mm/oom/)
* [Life of a file read](../../mm/life-of-read/)
* [File-backed mmap and page faults](../../mm/file-mmap/)
* [What happens during swapping](../../mm/swapping/)
```
Explainers
```
Explainers
* [Virtual vs Physical vs Resident](../../mm/virtual-physical-resident/)
* [Memory Overcommit](../../mm/overcommit/)
* [brk vs mmap](../../mm/brk-vs-mmap/)
* [Contiguous Memory](../../mm/contiguous-memory/)
* [Copy-on-Write](../../mm/cow/)
```
Boot & Subsystems
```
Boot & Subsystems
* [memblock](../../mm/memblock/)
* [Memory Reservation](../../mm/memory-reservation/)
* [Boot Page Tables](../../mm/boot-page-tables/)
* [NUMA Topology (ACPI SRAT/SLIT)](../../mm/numa-acpi-srat/)
* [CMA](../../mm/cma/)
* [DMA](../../mm/dma/)
* [Device Coherency](../../mm/device-coherency/)
* [PCI BAR Mapping](../../mm/pci-bar-mapping/)
* [hugetlbfs vs THP](../../mm/hugetlbfs-vs-thp/)
* [1GB Huge Pages](../../mm/hugepages-1gb/)
```
Tuning
```
Tuning
* [PSI](../../mm/psi/)
* [Sysctl Reference](../../mm/sysctl-reference/)
* [Containers](../../mm/tuning-containers/)
* [Databases](../../mm/tuning-databases/)
* [Memory Bandwidth](../../mm/memory-bandwidth/)
* [Swap Thrashing](../../mm/swap-thrashing/)
```
Debugging
```
Debugging
* [KASAN](../../mm/kasan/)
* [KFENCE](../../mm/kfence/)
* [Kmemleak](../../mm/kmemleak/)
* [Page Poisoning](../../mm/page-poisoning/)
* [MM Tracepoints](../../mm/mm-tracepoints/)
* [Fault Injection](../../mm/fault-injection/)
* [Why is my process slow?](../../mm/why-is-my-process-slow/)
* [Reading an OOM log](../../mm/reading-oom-log/)
* [OOM Debugging](../../mm/oom-debugging/)
* [Understanding /proc/meminfo](../../mm/understanding-proc-meminfo/)
* [Understanding /proc/vmstat](../../mm/understanding-proc-vmstat/)
* [/proc/meminfo reference](../../mm/proc-meminfo/)
* [/proc/vmstat reference](../../mm/proc-vmstat/)
```
Bugs
```
Bugs
* [War Stories: Performance Regressions](../../mm/war-stories-regressions/)
* [War Stories: CVE Case Studies](../../mm/war-stories-cves/)
* [War Stories: Bug Incident Narratives](../../mm/war-stories-bugs/)
```
Reference
```
Reference
* [Glossary](../../mm/glossary/)
```
IOMMU and DMA
IOMMU and DMA
IOMMU Architecture
DMA API
IOVA Allocator
Shared Virtual Addressing
VFIO Internals
IOMMU War Stories
Scheduling & Concurrency
Scheduling & Concurrency
Scheduling & Concurrency
Scheduler
Scheduler
Fundamentals
```
Fundamentals
* [Scheduler Evolution](../../sched/scheduler-evolution/)
* [Scheduler Classes](../../sched/scheduler-classes/)
* [CFS](../../sched/cfs/)
* [EEVDF](../../sched/eevdf/)
* [sched\_ext (BPF Scheduling)](../../sched/sched-ext/)
* [Runqueues & Task Selection](../../sched/runqueues/)
```
Lifecycle
```
Lifecycle
* [Life of a Context Switch](../../sched/context-switch/)
* [What Happens When a Process Wakes Up](../../sched/wakeup/)
* [What Happens When You fork()](../../sched/sched-fork/)
```
Real-Time
```
Real-Time
* [RT Scheduler](../../sched/rt-scheduler/)
* [SCHED\_DEADLINE](../../sched/deadline/)
* [Priority Inversion & PI Mutexes](../../sched/pi-mutexes/)
```
Resource Control & Topology
```
Resource Control & Topology
* [CPU cgroup (v1 vs v2)](../../sched/cpu-cgroup/)
* [CPU Bandwidth Control](../../sched/cpu-bandwidth/)
* [cpuset](../../sched/cpuset/)
* [Scheduling Domains](../../sched/sched-domains/)
* [CPU Affinity](../../sched/cpu-affinity/)
```
Advanced
```
Advanced
* [Load Balancing](../../sched/load-balancing/)
* [NUMA Automatic Balancing](../../sched/numa-balancing/)
* [Energy-Aware Scheduling](../../sched/eas/)
* [Preemption Model](../../sched/preemption/)
* [The Scheduling Tick](../../sched/sched-tick/)
* [Real-Time Linux Tuning](../../sched/rt-tuning/)
```
Debugging & Observability
```
Debugging & Observability
* [Scheduler Statistics](../../sched/schedstat/)
* [Scheduler Tracing](../../sched/sched-tracing/)
* [Scheduler Tuning](../../sched/sched-tuning/)
```
War Stories
```
War Stories
* [Scheduler War Stories](../../sched/war-stories/)
* [The DEADLINE Lock Holder That Forgot to Inherit on the Way Down](../../sched/war-stories/deadline-pi-deboost/)
* [The Cost of Asking "Is There Any Work For Me?" Too Often](../../sched/war-stories/newidle-balance-cost/)
* [PSI Polling: A Waitqueue That Outlived the cgroup That Owned It](../../sched/war-stories/psi-trigger-uaf/)
* [wake\_wide(): A Heuristic That Helps One Workload by Hurting Another](../../sched/war-stories/wake-wide-heuristic/)
* [The CFS Bandwidth Slice That Expired Before It Was Spent](../../sched/war-stories/cfs-bandwidth-throttling/)
```
Locking
Locking
Fundamentals
```
Fundamentals
* [Spinlock and raw\_spinlock](../../locking/spinlock/)
* [Mutex and rt\_mutex](../../locking/mutex/)
* [rwlock and rwsem](../../locking/rwlock-rwsem/)
* [RCU (Read-Copy-Update)](../../locking/rcu/)
* [Seqlock](../../locking/seqlock/)
```
Advanced
```
Advanced
* [Atomic Operations and Memory Barriers](../../locking/atomics/)
* [Per-CPU Variables](../../locking/percpu/)
* [Lockdep](../../locking/lockdep/)
* [Lock Contention Debugging](../../locking/lock-debugging/)
* [Futex Internals](../../locking/futex/)
* [SRCU](../../locking/srcu/)
* [Completions and Wait Queues](../../locking/completions/)
* [PREEMPT\_RT: Twenty Years to Mainline](../../locking/preempt-rt/)
```
War Stories
```
War Stories
* [Locking War Stories](../../locking/war-stories/)
* [The Deadlock Detector That Scheduled While Atomic](../../locking/war-stories/rtmutex-deadlock-detector-atomic-sleep/)
* [The PI-Futex Fixup That Had No Answer for a Permanent Fault](../../locking/war-stories/pi-futex-fixup-owner-uaf/)
* [Towelroot: The Missing Check on the Requeuer's Half of the Pair](../../locking/war-stories/towelroot-futex-requeue/)
* [The PI-Mutex Origin Story](../../locking/war-stories/pi-mutex-origin/)
```
Interrupts
Interrupts
Fundamentals
```
Fundamentals
* [Interrupt Handling Overview](../../interrupts/interrupts/)
* [IRQ Descriptor and irq\_chip](../../interrupts/irq-desc/)
* [request\_irq and free\_irq](../../interrupts/request-irq/)
* [Threaded IRQs](../../interrupts/threaded-irq/)
* [IRQ Affinity and CPU Isolation](../../interrupts/irq-affinity/)
* [MSI and MSI-X](../../interrupts/msi-msix/)
```
Deferred Work
```
Deferred Work
* [Softirqs](../../interrupts/softirq/)
* [Tasklets](../../interrupts/tasklets/)
* [Workqueues](../../interrupts/workqueues/)
* [Workqueue Internals (cmwq)](../../interrupts/workqueue-internals/)
* [Timers and hrtimers](../../interrupts/timers/)
```
War Stories
```
War Stories
* [Interrupt War Stories](../../interrupts/war-stories/)
* [The Vector Leak That Needed Two CPUs to Go Offline in the Wrong Order](../../interrupts/war-stories/vector-leak-cpu-offline/)
* [The IPI Verifier That Trusted Its Own Caller](../../interrupts/war-stories/ipi-send-verify-null-deref/)
* [The Warning That Vector Space Was Silently Breaking Affinity](../../interrupts/war-stories/vector-exhaustion-silent-affinity-break/)
* [The Affinity Notifier That Outlived Its Own Reference Count](../../interrupts/war-stories/affinity-notifier-uaf/)
```
IPC
IPC
Signals
Pipes and FIFOs
Shared Memory and Semaphores
eventfd and signalfd
POSIX Message Queues
Unix Domain Sockets
SysV Semaphores and Message Queues
IPC War Stories
Storage & I/O
Storage & I/O
Storage & I/O
VFS
VFS
Fundamentals
```
Fundamentals
* [VFS Objects: superblock, inode, dentry, file](../../vfs/vfs-objects/)
* [Path Resolution](../../vfs/namei/)
* [File Operations](../../vfs/file-ops/)
* [Filesystem Registration and Mounting](../../vfs/mounting/)
```
Lifecycle
```
Lifecycle
* [Life of a write() Syscall](../../vfs/life-of-write/)
* [Dentry and Inode Caches](../../vfs/dcache-icache/)
```
Advanced
```
Advanced
* [splice, sendfile, copy\_file\_range](../../vfs/splice-sendfile/)
* [inotify and fanotify](../../vfs/inotify/)
* [Extended Attributes (xattr)](../../vfs/xattr/)
* [procfs and sysfs](../../vfs/procfs-sysfs/)
```
War Stories
```
War Stories
* [VFS War Stories](../../vfs/war-stories/)
* [The Dentry-Cache Walk Livelock](../../vfs/war-stories/dentry-cache-livelock/)
* [Sequoia: The seq\_file Size-Truncation Overflow](../../vfs/war-stories/sequoia-seq-file-overflow/)
* [OverlayFS: UID Mapping Confusion](../../vfs/war-stories/overlayfs-uid-confusion/)
* [OverlayFS: Capability-Xattr Bypass](../../vfs/war-stories/overlayfs-capability-bypass/)
```
Filesystems
Filesystems
ext4
ext4 Journaling (JBD2)
tmpfs and ramfs
btrfs
XFS
XFS
Table of contents
Why XFS?
Allocation Groups
B-tree structures
Free space B-trees (bnobt and cntbt)
Inode B-tree (inobt) and free inode B-tree (finobt)
Reverse mapping B-tree (rmapbt)
Inode format
Extent format * Delayed allocation * XFS journal (xlog)
Committed Item List (CIL) * Online repair (XFS 5.19+) * Quotas * Performance tuning * Observability * Further reading
OverlayFS
Crash Consistency and Recovery
iomap: Extent-Based I/O
FUSE: Filesystems in Userspace
War Stories
Block Layer
Block Layer
Block Layer Overview
Life of a Block I/O
bio and request structures
blk-mq (Multi-Queue)
I/O Schedulers
Block Cgroup (I/O Control)
NVMe Driver
dm-verity (Integrity)
War Stories
Observability
I/O Patterns
I/O Patterns
Life of a Write
Buffered I/O and the Page Cache
Readahead
Page Cache Writeback
Memory-Mapped I/O
Direct I/O
Vectored I/O (Scatter-Gather)
splice, sendfile, and Zero-Copy
fallocate and File Space Management
Async I/O Evolution
Observability
Tuning Storage I/O
Buffered vs Direct I/O
I/O Consistency and Ordering
fsync, fdatasync, and O_SYNC
pread / pwrite and RWF flags
I/O Polling
I/O Priorities (ionice)
I/O Bandwidth
Tuning for Streaming Workloads
Debugging I/O Hangs
Understanding /proc/diskstats
War Stories
io_uring
io_uring
Life of an io_uring Request
Architecture and Rings
Operations and Advanced Features
Fixed Buffers and Files
Multishot, Linked Requests, and Probing
Networking with io_uring
io_uring vs epoll
Security Model
War Stories
Devices & Drivers
Devices & Drivers
Devices & Drivers
Device Drivers
Device Drivers
Linux Device Model
Platform Drivers
Character and Misc Devices
PCI Drivers
Device Tree
I2C and SPI Drivers
War Stories
War Stories
Device Drivers War Stories
The uevent_show() Fix That Deadlocked Driver Detach
The kobject Path Race That Needed a Retry, Not a Lock
fw_devlink=on: The Default That Broke Boot Twice Before It Stuck
The Deferred-Probe Origin Story
USB
USB
Enumeration and Descriptors
URBs and Transfer Types
Host Controllers and Gadget Mode
War Stories
GPU / DRM
GPU / DRM
Kernel Mode Setting (KMS)
GEM Buffer Objects and dma-buf
Command Submission, Fences, and the GPU Scheduler
War Stories
War Stories
DRM War Stories
The Xe TDR Recovery Regression Chain
The Scheduler Fairness Evolution
The msm GPU Recovery/Shrinker Deadlock
The drm_sched_entity_kill_jobs_cb Lockdep Deadlock
The NO_HANG False Positive
Audio / ALSA
Audio / ALSA
The PCM Data Path
ASoC: Audio for Embedded
War Stories
War Stories
ALSA War Stories
The 21-Year-Latent USB Mixer Teardown Use-After-Free
The USB Audio Clock Descriptor Out-of-Bounds Reads
Input / HID
Input / HID
The HID Subsystem
Gamepad Button Codes
War Stories
War Stories
Input/HID War Stories
The Uninitialized HID Report Buffer Kernel Memory Leak
The hid_validate_values() Type Confusion That a 2014 Bug Fix Introduced
TTY / Serial
TTY / Serial
Serial Core and UART Drivers
Line Disciplines, termios, and Pseudo-Terminals
War Stories
War Stories
TTY/Serial War Stories
The n_tty Echo Race: Nine Years From Fix to CISA's Exploited-in-the-Wild List
The pty_write() Lock That Was Fixed, Un-Fixed, and Fixed Again
Networking & BPF
Networking & BPF
Networking & BPF
Networking
Networking
Fundamentals
```
Fundamentals
* [Why Is the Network Stack So Complex?](../../net/network-stack-overview/)
* [sk\_buff: The Network Buffer](../../net/sk-buff/)
* [Socket Layer Overview](../../net/socket-layer/)
* [epoll Internals](../../net/epoll/)
* [Network Device and NAPI](../../net/napi/)
```
Lifecycle
```
Lifecycle
* [Life of a Packet (receive)](../../net/life-of-packet-rx/)
* [Life of a Packet (transmit)](../../net/life-of-packet-tx/)
* [What Happens When You connect()](../../net/connect/)
```
TCP/IP
```
TCP/IP
* [TCP Implementation](../../net/tcp/)
* [TCP Congestion Control](../../net/tcp-congestion/)
* [UDP Internals](../../net/udp/)
* [IP Routing](../../net/ip-routing/)
```
Filtering
```
Filtering
* [Netfilter Architecture](../../net/netfilter/)
* [nftables vs iptables](../../net/nftables-iptables/)
* [Connection Tracking](../../net/conntrack/)
* [Flowtable Fast Path](../../net/flowtable/)
```
XDP & TC
```
XDP & TC
* [XDP (eXpress Data Path)](../../net/xdp/)
* [AF\_XDP Sockets](../../net/af-xdp/)
* [TC and qdisc](../../net/tc-qdisc/)
```
Advanced
```
Advanced
* [Container Networking](../../net/container-networking/)
* [Network Namespaces](../../net/net-namespaces/)
* [TUN/TAP Virtual Devices](../../net/tun-tap/)
* [AF\_PACKET Raw Sockets](../../net/packet-socket/)
* [Kernel TLS (kTLS)](../../net/ktls/)
* [Netlink](../../net/netlink/)
```
Debugging & Observability
```
Debugging & Observability
* [Network Debugging with ss and ip](../../net/net-debugging/)
* [Network Tracing](../../net/net-tracing/)
* [Understanding /proc/net/snmp](../../net/proc-snmp/)
* [Network Buffer Tuning](../../net/net-buffer-tuning/)
```
War Stories
```
War Stories
* [Network War Stories](../../net/war-stories/)
* [The net/sched act\_api Filter-Delete Race](../../net/war-stories/act-api-uaf/)
* [Netfilter x\_tables Heap Overflow](../../net/war-stories/netfilter-xtables/)
* [The TCP SACK Panic](../../net/war-stories/sack-panic/)
* [SegmentSmack](../../net/war-stories/segmentsmack/)
* [UDP UFO Path-Switch Corruption](../../net/war-stories/udp-ufo/)
* [AF\_PACKET Privilege Escalation](../../net/war-stories/af-packet/)
* [The Challenge-ACK Side Channel](../../net/war-stories/challenge-ack/)
```
BPF/eBPF
BPF/eBPF
Architecture & Program Types
BPF Maps
BPF Verifier
BPF Security Model
BTF and CO-RE
Helpers, kfuncs, and the JIT
libbpf and Skeletons
BPF Ring Buffer
BPF Networking (TC, cgroup, sockmap)
War Stories
War Stories
BPF War Stories
Spectre in the BPF Verifier
Unprivileged BPF Off by Default
ALU32 Bitwise Bounds Tracking
32-Bit Unsigned Bounds Propagation
The jmp32 Bounds Regression
Sign Extension in check_alu_op()
Isolation & Security
Isolation & Security
Isolation & Security
Cgroups & Namespaces
Cgroups & Namespaces
Cgroup v2 Architecture
Resource Controllers
Namespaces
Container Isolation
io Controller
Cgroup BPF Programs
systemd and Cgroup Integration
War Stories
Security
Security
LSM Framework
Capabilities
seccomp BPF
Linux Audit
Credentials and User Namespaces
User Namespaces and uid Mapping
dm-crypt (Block Encryption)
fscrypt (Per-File Encryption)
SELinux
Kernel Hardening
Landlock Sandboxing
War Stories
War Stories
Security War Stories
Dirty Pipe
The fs_context Legacy Parameter Overflow
Stale ptracer Credentials
Nested User Namespace UID/GID Mapping
Virtualization
Virtualization
KVM Architecture
Memory Virtualization
virtio
VFIO Device Passthrough
KVM Exit Handling
KVM Live Migration
Nested Virtualization
War Stories
War Stories
Virtualization War Stories
MDS: The Mitigation That Flushed the Buffers Too Early
vhost: The Dirty-Log Counter That Forgot Zero-Length Descriptors
The Nested-VMX Refactor That Forgot One Field on the Error Path
L1TF: When a Not-Present Page Table Entry Wasn't Not-Present Enough
VENOM: The Floppy Controller Nobody Turned Off
Crypto
Crypto
Kernel Crypto API
dm-crypt and fscrypt
crypto_engine: Hardware Offload
Kernel Keyring
Random Number Generation
Crypto War Stories
Live Patching
Live Patching
Kernel Live Patching
KLP Consistency Model
Cumulative Patches and Atomic Replace
KLP State: Custom Consistency Checks
kGraft vs. kpatch History
kexec
War Stories
Observability
Observability
Observability
Tracing
Tracing
ftrace
ftrace Advanced
Ring Buffer and tracefs
Kprobes and Tracepoints
Trace Events and Dynamic Events
perf Events
perf Profiling Advanced
War Stories
uprobes and USDT
BPF for Tracing
Kernel Debugging
Kernel Debugging
KGDB
kdump and crash
Oops Analysis
KCSAN (Data Race Detector)
syzkaller Fuzzing
KASAN and KFENCE
lockdep in Practice
War Stories
Power Management
Power Management
cpufreq and P-states
cpuidle and C-states
Thermal Management
Runtime PM
System Suspend
Power Domains and genpd
Power Capping and RAPL
War Stories
What's New
About
About
About
Contributing
Table of contents
Why XFS?
Allocation Groups
B-tree structures
Free space B-trees (bnobt and cntbt)
Inode B-tree (inobt) and free inode B-tree (finobt)
Reverse mapping B-tree (rmapbt)
Inode format
Extent format
Delayed allocation
XFS journal (xlog)
Committed Item List (CIL)
Online repair (XFS 5.19+)
Quotas
Performance tuning
Observability
Further reading
XFS: High-Performance Journaling Filesystem
Allocation groups, B-tree index structures, delayed allocation, and online repair
Why XFS?
XFS was originally developed at SGI for IRIX in 1993, then ported to Linux by Steve Lord and the SGI team; it was merged into the mainline kernel in Linux 2.5.36 (2002). It excels at:
Large files and filesystems: up to 8 EiB volumes, 8 EiB files
High concurrency: per-allocation-group locking, minimal global contention
Metadata performance: B-tree indexes for extents, inodes, and free space
Online operations: defrag, grow, and repair while mounted
| Feature | ext4 | XFS | Btrfs |
| --- | --- | --- | --- |
| Max filesystem | 1 EiB | 8 EiB | 16 EiB |
| Max file size | 16 TiB | 8 EiB | 16 EiB |
| Delayed alloc | Yes | Yes | Yes |
| Journal | JBD2 | Internal (xlog) | None (CoW) |
| Checksums | Metadata only | Metadata + dir | All blocks |
| Online repair | No | Yes (5.19+) | Yes (btrfs scrub) |
| Reflinks | No | Yes | Yes |
| Quotas | Yes | Yes | Yes |
| Realtime section | No | Yes | No |
Allocation Groups
XFS divides the filesystem into Allocation Groups (AGs). Each AG manages its own inodes, free space, and B-trees independently:
```
XFS filesystem:
┌──────────────────────────────────────────────────────────┐
│ Superblock │ AG 0 │ AG 1 │ AG 2 │ AG 3 │ ... │ AG N-1    │
└──────────────────────────────────────────────────────────┘
              Each AG:
              ┌────────────────────────────────────────┐
              │ AG superblock (agf + agi + agfl)       │
              │ Free space B-tree 1 (by block number)  │
              │ Free space B-tree 2 (by block count)   │
              │ Inode B-tree                           │
              │ Free inode B-tree                      │
              │ Reverse mapping B-tree (rmapbt)        │
              │ Reference count B-tree (refcntbt)      │
              │ [Data blocks and inodes]               │
              └────────────────────────────────────────┘
```
AG size defaults to roughly 1 GiB (power of 2 ≤ filesystem size / 4). The number of AGs determines the parallelism:
```
# Check AG count and size:
xfs_info /dev/sda1
# meta-data=/dev/sda1    isize=512  agcount=16, agsize=6553600 blks
#          =             sectsz=512   attr=2, projid32bit=1
#          =             crc=1        finobt=1, sparse=1, rmapbt=1
# data     =             bsize=4096   blocks=104857600, imaxpct=25
# naming   =version 2    bsize=4096   ascii-ci=0, ftype=1
# log      =internal     bsize=4096   blocks=51200, version=2
#          =             sectsz=512   sunit=0 blks, lazy-count=1
# realtime =none         extsz=4096   blocks=0, rtextents=0
```
B-tree structures
Free space B-trees (bnobt and cntbt)
Two B-trees track free space, allowing O(log n) allocation:
```
/* Free extent record: */
struct xfs_alloc_rec {
    __be32  ar_startblock;  /* starting block number */
    __be32  ar_blockcount;  /* number of free blocks */
};
/* bnobt: keyed by startblock (for contiguous allocation near a hint) */
/* cntbt: keyed by blockcount (for best-fit allocation by size) */
```
```
# Dump free space B-tree:
xfs_db -c 'ag 0' -c 'agf' -c 'print' /dev/sda1
# magicnum = 0x58414746   (XAGF)
# versionnum = 1
# seqno = 0
# length = 6553600
# bnoroot = 2
# cntroot = 3
# bnolevel = 2
# cntlevel = 2
# freeblks = 5234567
```
Inode B-tree (inobt) and free inode B-tree (finobt)
```
/* Inode chunk record: 64 inodes per chunk */
struct xfs_inobt_rec {
    __be32  ir_startino;   /* first inode number in chunk */
    __be16  ir_holemask;   /* holes in the inode chunk (sparse inodes) */
    __u8    ir_count;      /* # of inodes in this record */
    __u8    ir_freecount;  /* # of free inodes */
    __be64  ir_free;       /* bitmask of free inodes */
};
/* finobt: same format, but only records with ir_freecount > 0 */
/* finobt allows O(log n) free inode lookup instead of scanning inobt */
```
Reverse mapping B-tree (rmapbt)
Introduced in Linux 4.8. Every allocated block is back-referenced to its owner:
```
struct xfs_rmap_rec {
    __be32  rm_startblock; /* start block of extent */
    __be32  rm_blockcount; /* length of extent */
    __be64  rm_owner;      /* owner (inode#, or XFS_RMAP_OWN_* for metadata) */
    __be64  rm_offset;     /* file offset (for data extents) */
    /* flags: unwritten, attr fork, bmbt block */
};
```
rmapbt enables: online repair (find which inode owns a corrupt block), online scrub, and reflink COW tracking.
Inode format
XFS inodes are 512 bytes (configurable to 256 or 2048):
```
struct xfs_dinode {
    __be16  di_magic;      /* 0x494e "IN" */
    __be16  di_mode;       /* file type + permissions */
    __u8    di_version;    /* inode version 1/2/3 */
    __u8    di_format;     /* XFS_DINODE_FMT_* */
    __be64  di_size;
    __be64  di_nblocks;    /* # of data + attr blocks */
    __be32  di_extsize;    /* extent size hint */
    __be32  di_nextents;   /* # of data extents */
    __be16  di_anextents;  /* # of attr extents */
    __be64  di_atime;
    __be64  di_mtime;
    __be64  di_ctime;
    __be64  di_crtime;     /* v3: creation time */
    __be64  di_ino;        /* v3: inode number (self-identification) */
    uuid_t  di_uuid;       /* v3: filesystem UUID */
    /* ... checksum, flags ... */
    /* Followed by: data fork (extents or B-tree root or inline data) */
};

/* di_format values: */
/* XFS_DINODE_FMT_DEV:    special file, device number inline */
/* XFS_DINODE_FMT_LOCAL:  data inline (small files/dirs) */
/* XFS_DINODE_FMT_EXTENTS: extent list fits in inode */
/* XFS_DINODE_FMT_BTREE:  B-tree rooted in inode (many extents) */
```
Extent format
XFS stores extents in a compact 128-bit format:
```
/* xfs_bmbt_rec: 128-bit packed extent record */
/* Bits:
   [127]      unwritten flag
   [126:73]   file offset in blocks (54 bits)
   [72:21]    start block (52 bits)
   [20:0]     block count (21 bits, max 2M blocks per extent)
*/
```
Up to ~20 extents fit inline in the inode. Beyond that, a B-tree (bmbt) is rooted in the inode.
Delayed allocation
XFS uses delayed allocation to improve write performance. Instead of allocating disk blocks immediately on write, XFS reserves space in memory and delays the actual allocation until writeback:
```
write() → page cache → dirty pages
                           ↓ (delayed: no block allocation yet)
                    speculative reservation (in-memory)
                           ↓ (at writeback time)
                    actual allocation from cntbt
                    extent map updated
                    blocks written to disk
```
Benefits:
Consecutive writes can be merged into large extents
Allocation happens when more context is available (full file size known)
Fewer, larger extents → less fragmentation
```
# Monitor allocation statistics:
xfs_io -c 'statfs' /data
# geometry.rtextsize = 0
# geometry.rtblocks = 0

# Check fragmentation:
xfs_db -c 'freesp -s' /dev/sda1
# from      to extents  blocks    pct
#    1       1  123456  123456   5.40
#    2       3   23456   46912   2.06
# ...

# Defragment:
xfs_fsr /dev/sda1       # filesystem reorganizer
```
XFS journal (xlog)
XFS uses its own journaling (xlog), separate from JBD2:
```
Journal write sequence:
  1. Begin transaction (xfs_trans_alloc)
  2. Lock and log modified buffers (xfs_buf_item_log)
  3. Commit transaction → write log records to circular journal
  4. Async: CIL (Committed Item List) batches commits
  5. Checkpoint: write all modified metadata to its real location
  6. Log tail advances: journal space is freed

On crash recovery:
  xlog_recover() replays committed transactions since last checkpoint
```
Committed Item List (CIL)
The CIL is XFS's equivalent of JBD2's running transaction, but with delayed flushing. Delayed logging (log intent items) was designed and implemented by Dave Chinner:
```
/* Multiple transactions are batched into one CIL push: */
/* - xfs_log_commit_cil() adds items to in-memory CIL */
/* - When CIL exceeds threshold (1/4 log), push to disk */
/* - One xlog_write() for many transactions → fewer I/Os */
```
```
# Journal stats:
xfs_logprint -t /dev/sda1 | head -30

# Check journal size:
xfs_info /dev/sda1 | grep log
# log  =internal   bsize=4096  blocks=51200, version=2
# Journal: 51200 * 4096 = 200MB internal log
```
Online repair (XFS 5.19+)
A unique XFS feature: repair the filesystem while it is mounted:
```
# Online scrub: check for inconsistencies (read-only, safe):
xfs_scrub /data
# Phase 1: Check internal metadata.
# Phase 2: Scan directory tree.
# Phase 3: Check directory connectivity.
# Phase 4: Verify inode disk data.
# Phase 5: Check summary counters.

# Aggressive: also repair found issues:
xfs_scrub -n /data   # dry run: just report
xfs_scrub /data      # repair in-place

# Traditional offline repair (unmounted):
xfs_repair /dev/sda1
```
Scrub works by cross-referencing B-trees: the rmapbt knows every allocated block, so the scrubber can verify that every block referenced by the extent B-tree is also in the rmapbt.
Quotas
```
# Enable quota at mount:
mount -o uquota /dev/sda1 /data     # user quota
mount -o gquota /dev/sda1 /data     # group quota
mount -o pquota /dev/sda1 /data     # project quota (for directories)

# Set limits:
xfs_quota -x -c 'limit bsoft=1g bhard=2g user1' /data
xfs_quota -x -c 'limit -p bsoft=10g bhard=20g 100' /data  # project 100

# Report:
xfs_quota -c 'quota -h user1' /data
xfs_quota -c 'df -h' /data

# Project quota: track a directory tree
echo "100:/data/project1" >> /etc/projects
echo "100:Project One" >> /etc/projid
xfs_quota -x -c 'project -s 100' /data  # assign directory to project
```
Performance tuning
```
# Optimal mkfs for a specific workload:
mkfs.xfs \
    -b size=4096 \          # block size (4K default)
    -l size=256m \          # journal size (larger = better burst)
    -d agcount=32 \         # 32 AGs = 32-way parallelism
    -i size=512 \           # inode size (512B, or 256B for small files)
    /dev/sda1

# Mount options:
mount -o noatime,largeio,inode64 /dev/sda1 /data
# noatime:  skip atime updates (reduces writes)
# largeio:  512KB I/O for striped storage
# inode64:  allocate inodes throughout filesystem (not just first 1TB)

# Allocator hints: tell XFS about RAID geometry
mkfs.xfs -d su=64k,sw=4 /dev/md0
# su=stripe unit (64K), sw=stripe width (4 disks)
```
Observability
```
# XFS statistics:
cat /proc/fs/xfs/stat
# extent_alloc 12345 678 90123 456
# abt 0 0 0 0       ← alloc B-tree operations
# blk_map ...
# bmbt ...          ← extent B-tree operations
# dir ...           ← directory operations
# trans ...         ← transaction statistics

# IO stats:
xfs_io -c 'fiemap' /data/bigfile  # show extent map for a file

# Trace XFS B-tree operations:
bpftrace -e 'kprobe:xfs_alloc_ag_vextent { @[probe] = count(); }'

# Check inode count:
df -i /data

# Detailed space usage:
xfs_db -c 'freesp -d' /dev/sda1
```
Further reading
ext4 Journaling (JBD2) — alternative journaling approach
Btrfs — CoW filesystem comparison
blk-mq — block layer XFS submits I/O through
Page Cache — XFS uses page cache for buffered I/O
Kernel docs: XFS — XFS developer documentation
Kernel docs: XFS delayed logging design — the log architecture in depth
Kernel docs: XFS self-describing metadata — v5 on-disk format with per-block CRCs
fs/xfs/ — XFS implementation
xfsprogs — mkfs.xfs, xfs_info, xfs_repair, xfs_scrub, xfs_io
var target=document.getElementById(location.hash.slice(1));target&&target.name&&(target.checked=target.name.startsWith("__tabbed_"))
Back to top
[Previous
btrfs](../btrfs/) [Next
OverlayFS](../overlayfs/)
{"annotate": null, "base": "../..", "features": ["navigation.tabs", "navigation.indexes", "navigation.top", "navigation.footer", "content.code.copy", "search.highlight", "search.share"], "search": "../../assets/javascripts/workers/search.2c215733.min.js", "tags": null, "translations": {"clipboard.copied": "Copied to clipboard", "clipboard.copy": "Copy to clipboard", "search.result.more.one": "1 more on this page", "search.result.more.other": "# more on this page", "search.result.none": "No matching documents", "search.result.one": "1 matching document", "search.result.other": "# matching documents", "search.result.placeholder": "Type to start searching", "search.result.term.missing": "Missing", "select.version": "Select version"}, "version": null}