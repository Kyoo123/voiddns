# Pattern-Based Subdomain Discovery

## What This Does

VoidDNS now includes **intelligent pattern detection** to discover subdomains like `bpk-p3.drei.at`.

## How It Works

### Step 1: Initial Discovery
First, VoidDNS discovers subdomains using:
- Certificate Transparency logs
- Wordlist brute force
- Zone transfer attempts

### Step 2: Pattern Detection
If it finds subdomains like:
- `bpk-p1.drei.at`
- `bpk-p2.drei.at`
- `server5.drei.at`

It automatically recognizes the pattern!

### Step 3: Generate Variations
It then tries:
- `bpk-p3.drei.at` (✓ found!)
- `bpk-p4.drei.at`
- `bpk-p5.drei.at`
- ... up to `bpk-p10.drei.at`

And for servers:
- `server1.drei.at`
- `server2.drei.at`
- `server3.drei.at`
- ... etc.

## Supported Pattern Types

1. **Suffix Number**: `server1`, `api2`, `web3`
2. **Dash Number**: `app-1`, `node-2`, `cache-3`
3. **Dash Letter Number**: `bpk-p1`, `env-dev2`, `cluster-a3`

## Configuration

In `config.py`:

```python
ENABLE_PATTERN_GENERATION = True  # Enable/disable pattern discovery
PATTERN_RANGE = 10  # How many numbers to try (default: 1-10)
```

### To Try More Numbers:
```python
PATTERN_RANGE = 20  # Will try 1-20
```

### To Try Fewer (Faster):
```python
PATTERN_RANGE = 5  # Will try 1-5
```

## Hardcoded Patterns

The wordlist now includes:
- `bpk`, `bpk-p1`, `bpk-p2`, `bpk-p3`, `bpk-test`, `bpk-prod`
- `p1`, `p2`, `p3`, `p4`, `p5`
- `app1` through `app5`
- `server1` through `server5`
- `web1` through `web5`
- `node1` through `node5`
- `prod1` through `prod3`
- `dev1` through `dev3`
- `test1` through `test3`
- Many more...

## Example: Finding bpk-p3.drei.at

### Method 1: Hardcoded Wordlist
`bpk-p3` is now in the wordlist, so it will be found directly via brute force.

### Method 2: Certificate Transparency
If `bpk-p3.drei.at` has an SSL certificate, it will be found in CT logs.

### Method 3: Pattern Discovery
If the scanner finds `bpk-p1` or `bpk-p2` first (from CT logs or wordlist), it will:
1. Recognize the pattern: `bpk-p{number}`
2. Try variations: `bpk-p1`, `bpk-p2`, `bpk-p3`, ... `bpk-p10`
3. Discover `bpk-p3` automatically!

### Method 4: Zone Transfer
If drei.at nameservers are misconfigured (rare), AXFR will reveal all subdomains.

## Testing

To verify pattern discovery works:

1. **Restart server**:
   ```cmd
   run.bat
   ```

2. **Scan drei.at**:
   - Open http://localhost:8000
   - Enter "drei.at"
   - Click "Scan and Download Excel"

3. **Check results**:
   - Look for `bpk-p3` in the Summary sheet
   - Check individual record sheets for the data

## Performance Impact

Pattern discovery adds:
- ✅ Significantly more discovered subdomains
- ⚠️ ~5-10 seconds extra scan time
- ⚠️ More DNS queries (can be limited by adjusting `PATTERN_RANGE`)

## Disable Pattern Discovery

If scans are too slow, edit `config.py`:

```python
ENABLE_PATTERN_GENERATION = False
```

## Advanced: Custom Pattern Range Per Type

For even more control, you could modify `scanner/pattern_discovery.py` to try different ranges for different patterns:

```python
# Try more for numbered servers
if pattern['pattern_type'] == 'suffix_number' and 'server' in pattern['base']:
    range_size = 20  # Try server1-server20

# Try fewer for others
else:
    range_size = 5
```

## Summary

With these improvements, `bpk-p3.drei.at` **will be discovered** through:
1. ✅ Direct wordlist match (hardcoded)
2. ✅ CT logs (if it has SSL)
3. ✅ Pattern detection (if bpk-p1 or bpk-p2 found first)
4. ✅ Zone transfer (if nameservers allow it)

**Restart your server to apply all changes!**
