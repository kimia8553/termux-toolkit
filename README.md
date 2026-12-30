# Termux Toolkit

A small, beginner-friendly command-line toolkit for checking an Android device from Termux.

**Current status:** early development (v0.1.0). This is a starter project, not an official diagnostic tool and not a guarantee of compatibility with every Android device.

## Features

- Show basic device and Android properties when available.
- Display CPU information.
- Show memory usage.
- Show storage usage for the current working directory.
- Check whether common network utilities are installed.
- Export a diagnostic report as a text file.
- Works without root; unavailable Android properties are shown as `unknown`.

## Requirements

- Python 3.9+
- Termux (recommended) or a Linux/macOS terminal

No third-party Python packages are required.

## Install on Termux

```bash
pkg update
pkg install python git -y
git clone https://github.com/YOUR-USERNAME/termux-toolkit.git
cd termux-toolkit
python main.py
```

Replace `YOUR-USERNAME` with your GitHub username after creating the repository.

## Run

```bash
python main.py
```

Or run a specific command:

```bash
python main.py device
python main.py cpu
python main.py memory
python main.py storage
python main.py network
python main.py report --output device-report.txt
```

## Privacy

The tool only reads local system information when a command is run. It does not upload data, contact a server, or collect analytics. Review a generated report before sharing it because it may contain device details.

## Development

Run the tests:

```bash
python -m unittest discover -s tests -v
```

## Contributing

Issues and pull requests are welcome. Please include:
- Android/Termux version (if relevant)
- The command you ran
- Expected and actual behavior
- A redacted error message

## Roadmap

- [ ] Add more device-property checks with graceful fallbacks
- [ ] Add JSON report export
- [ ] Add automated tests for command output
- [ ] Add translations

## License

MIT. See [LICENSE](LICENSE).
