# Agent-1 🤖

A Python-based AI coding assistant powered by Google's Gemini API - an open-source clone of Claude Code that helps developers with code-related tasks through intelligent conversational AI.

## 🌟 Features

- **AI-Powered Code Assistance**: Leverages Google's Gemini 2.5 Flash model for intelligent code generation and assistance
- **File System Operations**: Built-in functions to read file contents and list directory structures
- **Secure File Access**: Path validation to ensure operations stay within permitted directories
- **Verbose Mode**: Optional detailed output showing token usage and API statistics
- **Command-Line Interface**: Easy-to-use CLI for quick interactions

## 🚀 Getting Started

### Prerequisites

- Python 3.12 or higher
- A Google Gemini API key ([Get one here](https://ai.google.dev/))

### Installation

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd Agent-1
   ```

2. **Set up Python environment**

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**

   Using `uv` (recommended):

   ```bash
   uv pip install -e .
   ```

   Or using pip:

   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**

   Create a `.env` file in the project root:

   ```env
   GEMINI_API_KEY=your_api_key_here
   ```

## 💻 Usage

### Basic Usage

```bash
python main.py "Your prompt here"
```

### Verbose Mode

To see detailed information about token usage and API calls:

```bash
python main.py "Your prompt here" --verbose
```

### Example

```bash
python main.py "Explain how to implement a binary search algorithm in Python" --verbose
```

## 📁 Project Structure

```
Agent-1/
├── main.py                    # Main application entry point
├── functions/                 # Utility functions for file operations
│   ├── get_file_content.py   # Read file contents with security checks
│   └── get_files_info.py     # List directory contents
├── calculator/                # Example module/package
│   ├── main.py
│   ├── tests.py
│   └── pkg/
├── pyproject.toml            # Project metadata and dependencies
├── .env                      # Environment variables (not in git)
├── .gitignore               # Git ignore rules
└── README.md                # This file
```

## 🔧 Core Components

### File Operations

#### `get_file_content(working_directory, file_path)`

Safely reads file contents with:

- Path traversal protection
- File size limits (truncates at 10,000 characters)
- Error handling for missing or inaccessible files

#### `get_files_info(working_directory, directory)`

Lists directory contents with:

- File size information
- Directory/file type detection
- Security validation to prevent directory traversal

## 🛠️ Development

### Running Tests

```bash
# Test file content retrieval
python test_get_file_content.py

# Test file info listing
python test_get_files_info.py
```

### Adding New Features

1. Create your function in the `functions/` directory
2. Import and integrate it into `main.py`
3. Add corresponding tests

## 📦 Dependencies

- **google-genai** (v1.12.1): Google's Generative AI SDK
- **python-dotenv** (v1.1.0): Environment variable management

## 🔒 Security

- All file operations include path validation to prevent directory traversal attacks
- API keys are stored in environment variables (never commit `.env` to git)
- File content is automatically truncated to prevent memory issues

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes:

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is open source and available under the [MIT License](LICENSE).

## 🙏 Acknowledgments

- Inspired by Anthropic's Claude Code
- Powered by Google's Gemini AI
- Built with Python's modern tooling ecosystem

## 📞 Support

If you encounter any issues or have questions:

- Open an issue on GitHub
- Check existing issues for solutions
- Consult the [Google Gemini API documentation](https://ai.google.dev/docs)

## 🗺️ Roadmap

- [ ] Add function calling capabilities
- [ ] Implement multi-turn conversations
- [ ] Add code testing and execution features
- [ ] Support for multiple AI models
- [ ] Web interface for easier interaction
- [ ] Code refactoring suggestions
- [ ] Integration with popular IDEs

---

**Made with ❤️ by developers, for developers**
