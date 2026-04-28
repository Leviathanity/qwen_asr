import torch

total = torch.cuda.get_device_properties(0).total_memory / 1024**3
allocated = torch.cuda.memory_allocated(0) / 1024**3
reserved = torch.cuda.memory_reserved(0) / 1024**3
max_allocated = torch.cuda.max_memory_allocated(0) / 1024**3

with open('/tmp/mem_report.txt', 'w') as f:
    f.write(f'torch.cuda allocated:    {allocated:.2f} GiB\n')
    f.write(f'torch.cuda reserved:     {reserved:.2f} GiB\n')
    f.write(f'torch.cuda max_allocated: {max_allocated:.2f} GiB\n')
    f.write(f'GPU total memory:        {total:.2f} GiB\n')
    f.write('\n')
    
    mem_stats = torch.cuda.memory_stats(0)
    for key in sorted(mem_stats.keys()):
        if 'bytes' in key:
            val = mem_stats[key] / 1024**3
            if val > 0.001:
                f.write(f'  {key}: {val:.3f} GiB\n')

print('Report written to /tmp/mem_report.txt')
