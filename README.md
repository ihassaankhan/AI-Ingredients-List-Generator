# 🍳 AI Ingredients List Generator

An intelligent shopping list generator powered by AI that provides accurate ingredient quantities and location-based pricing for any dish.

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![Gradio](https://img.shields.io/badge/gradio-4.0+-orange.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

## ✨ Features

- 🤖 **AI-Powered**: Uses Groq's LLaMA 3.3 70B for intelligent ingredient list generation
- 🌍 **Multi-Country Support**: Accurate pricing for 30+ countries
- 📊 **Dynamic Scaling**: Automatically adjusts quantities for 1-20 persons
- 💰 **Budget Estimation**: Real-time cost calculation in local currency
- 🎨 **Modern UI**: Beautiful, responsive Gradio interface
- 🔄 **Reliable**: Fallback system ensures functionality even without API

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Groq API key

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/YOUR_USERNAME/AI-Ingredients-List-Generator.git
cd AI-Ingredients-List-Generator
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up API key**
```bash
# On Windows (Command Prompt)
set GROQ_API_KEY=your_api_key_here

# On Windows (PowerShell)
$env:GROQ_API_KEY="your_api_key_here"

# On Mac/Linux
export GROQ_API_KEY=your_api_key_here
```

4. **Run the application**
```bash
python app.py
```

5. **Open in browser**
```
Visit: http://localhost:7860
```

## 🎯 Usage

1. Enter the **dish name** you want to cook (e.g., "Chicken Biryani")
2. Select **number of persons** (1-20)
3. List **ingredients you already have** (optional)
4. Enter your **city** and **country**
5. Click **"Generate Shopping List"**
6. Get your shopping list with quantities and prices!

## 📊 Supported Countries

🇵🇰 Pakistan | 🇮🇳 India | 🇬🇧 UK | 🇺🇸 USA | 🇨🇦 Canada | 🇦🇺 Australia | 🇦🇪 UAE | 🇸🇦 Saudi Arabia | 🇶🇦 Qatar | 🇹🇷 Turkey | 🇲🇾 Malaysia | 🇸🇬 Singapore | 🇯🇵 Japan | 🇨🇳 China | 🇰🇷 South Korea | 🇹🇭 Thailand | 🇵🇭 Philippines | 🇮🇩 Indonesia | 🇻🇳 Vietnam | 🇲🇽 Mexico | 🇧🇷 Brazil | 🇿🇦 South Africa | 🇪🇬 Egypt | 🇳🇬 Nigeria | 🇰🇪 Kenya | 🇪🇺 Europe

And more! (30+ countries supported)

## 🛠️ Technology Stack

- **Language**: Python 3.8+
- **UI Framework**: Gradio 4.0+
- **AI Model**: LLaMA 3.3 70B (via Groq API)
- **HTTP Client**: Requests
- **Deployment**: Hugging Face Spaces / Google Colab

## 📁 Project Structure
```
AI-Ingredients-List-Generator/
├── app.py              # Main application
├── requirements.txt    # Python dependencies
├── README.md          # This file
├── .gitignore         # Git ignore rules
└── LICENSE            # MIT License
```

## 🌐 Live Demo

Try it live: [Hugging Face Spaces Link]

## 🔧 Configuration

### Exchange Rates (Updated: November 27, 2025)
- Pakistan: Rs 282.52/USD
- India: ₹84.2/USD
- UK: £0.76/USD
- Europe: €0.86/USD

### Pricing Database
100+ ingredients with November 2025 market rates based on USDA and BLS data.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👤 Author

**Hassaan Ahmed Khan**

- GitHub: [@YOUR_USERNAME](https://github.com/ihassaankhan)
- Email: contacthassaan@gmail.com

## 🙏 Acknowledgments

- Groq for providing fast LLM inference
- USDA and BLS for pricing data
- Hugging Face for hosting platform
- Gradio for the amazing UI framework

## 📞 Support

If you have any questions or issues, please open an issue on GitHub.

---

⭐ **Star this repo if you find it helpful!** ⭐
