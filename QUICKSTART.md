# VoidDNS - Quick Start Guide

Get VoidDNS running in 3 simple steps!

## 🚀 Quick Setup (Windows)

1. **Run the setup script**
   ```cmd
   setup.bat
   ```

2. **Start the application**
   ```cmd
   run.bat
   ```

3. **Open your browser**
   ```
   http://localhost:8000
   ```

That's it! 🎉

## 🚀 Quick Setup (Linux/Mac)

1. **Make scripts executable and run setup**
   ```bash
   chmod +x setup.sh run.sh
   ./setup.sh
   ```

2. **Start the application**
   ```bash
   ./run.sh
   ```

3. **Open your browser**
   ```
   http://localhost:8000
   ```

That's it! 🎉

## 📝 How to Use

1. Enter a domain name (e.g., `example.com`)
2. Click "Scan and Download Excel"
3. Wait for the scan to complete
4. Excel file downloads automatically

## ⚡ Example Domains to Test

Try scanning these domains:
- `google.com`
- `github.com`
- `cloudflare.com`
- Your own domain!

## 🛟 Troubleshooting

**Problem**: Setup script fails
- **Solution**: Ensure Python 3.8+ is installed and in your PATH

**Problem**: Port 8000 is already in use
- **Solution**: Edit `main.py` and change the port number in the last line

**Problem**: Browser shows "connection refused"
- **Solution**: Make sure the server is running (check console output)

## 📚 Need More Help?

Check the full documentation in `README.md`

## 🎯 What Gets Scanned?

- ✅ 19 different DNS record types
- ✅ Subdomains from Certificate Transparency logs
- ✅ Subdomains from wordlist (100+ common names)
- ✅ Automatic wildcard DNS filtering
- ✅ Professional Excel report with multiple sheets

## 🔧 Configuration

Want to customize? Edit `config.py` to change:
- DNS resolver
- Timeout settings
- Subdomain wordlist
- Concurrent query limits

Enjoy scanning! 🚀
