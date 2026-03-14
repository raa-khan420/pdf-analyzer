# 📄 PDF Analyzer — AI-Powered Document Q&A

> Upload any PDF and ask questions — powered by **Groq AI** and **LLaMA 3.3 70B**

![Python](https://img.shields.io/badge/Python-3.8+-blue?style=flat-square&logo=python)
![Flask](https://img.shields.io/badge/Flask-3.0-black?style=flat-square&logo=flask)
![Groq](https://img.shields.io/badge/Groq-LLaMA%203.3%2070B-orange?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

---

## ✨ Features

- 📎 **Drag & Drop PDF Upload** — simply drop your file
- 💬 **Ask Any Question** — AI reads and understands your document
- ⚡ **Instant Answers** — powered by Groq's ultra-fast inference
- 🎯 **Quick Prompt Chips** — one-click common questions
- ✍️ **Typewriter Effect** — smooth animated answers
- 🔒 **API Key Protected** — your key stays in your browser
- 📊 **Document Stats** — pages, word count displayed
- 🌙 **Dark Theme UI** — modern, clean design

---

## 🖥️ Demo

```
Upload PDF  →  Ask Question  →  Get AI Answer
```

**Example Questions:**
- *"Summarize this document in detail."*
- *"What are the key points?"*
- *"Are there any statistics mentioned?"*
- *"What recommendations does this document make?"*

---

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone https://github.com/YOUR_USERNAME/pdf-analyzer.git
cd pdf-analyzer
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Get Your Free Groq API Key
Go to [console.groq.com](https://console.groq.com) → Sign up → Create API Key (it's free!)

### 4. Run the App
```bash
python app.py
```

### 5. Open in Browser
```
http://localhost:5000
```

---

## 📁 Project Structure

```
pdf-analyzer/
│
├── app.py              # Main Flask app (backend + frontend combined)
├── requirements.txt    # Python dependencies
├── README.md           # This file
├── .gitignore          # Files to exclude from Git
└── LICENSE             # MIT License
```

> **Note:** The entire frontend (HTML, CSS, JS) is embedded inside `app.py` using Flask's `render_template_string`. No separate templates folder needed!

---

## 🛠️ Tech Stack

| Technology | Purpose |
|------------|---------|
| **Python 3.8+** | Backend language |
| **Flask** | Web framework |
| **Groq API** | AI inference engine |
| **LLaMA 3.3 70B** | Language model |
| **PyPDF2** | PDF text extraction |
| **HTML/CSS/JS** | Frontend (embedded) |

---

## ⚙️ How It Works

```
1. User uploads PDF
        ↓
2. PyPDF2 extracts text from all pages
        ↓
3. User types a question
        ↓
4. Flask sends PDF text + question to Groq API
        ↓
5. LLaMA 3.3 70B generates answer
        ↓
6. Answer displayed with typewriter animation
```

---

## 📋 Requirements

```
flask
groq
PyPDF2
```

---

## ⚠️ Limitations

- Maximum PDF size: **16MB**
- Text extraction only — **scanned/image PDFs not supported**
- Documents over ~12,000 words get truncated to fit the context window
- API key is entered in browser — **do not share your screen with your key visible**

---

## 🔮 Future Improvements

- [ ] Support for scanned PDFs (OCR integration)
- [ ] Chat history — ask follow-up questions
- [ ] Multiple PDF upload support
- [ ] Vector database integration for large documents (full RAG)
- [ ] Export answers as PDF/Word

---

## 🤝 Contributing

Contributions are welcome! Feel free to:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## 👨‍💻 Author

Built with ❤️ using Flask + Groq AI

⭐ **If you found this useful, please give it a star!**

---

*Made with Python · Flask · Groq · LLaMA 3.3 70B*
