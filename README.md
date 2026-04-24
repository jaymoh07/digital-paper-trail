# 🔍 Digital Paper Trail
### A Browser Privacy Audit Tool

> *"You have no idea how much data brokers already know about you."*

Digital Paper Trail is a web-based privacy audit tool that analyzes your exported browser history and reveals exactly what data brokers can infer about you — your age, interests, purchase intent, political leaning, and more.

---

## 🚀 Live Demo

Upload your own browser history or click **"Try Demo Data"** to see it in action instantly.

---

## ✨ Features

- 📂 **Upload browser history** — supports Chrome JSON and Firefox CSV exports
- 🔢 **Privacy Score** — calculated out of 100 across 5 risk dimensions
- 🕵️ **Data Broker Profile** — AI-generated persona based on your browsing patterns
- 📊 **Visual Dashboard** — charts, category breakdowns, and domain analysis
- ⬇️ **Download Report** — export your full privacy audit as a .txt file
- 🔒 **Privacy first** — no data is stored or transmitted anywhere

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3, Flask |
| Data Analysis | Pandas |
| Frontend | HTML, CSS, JavaScript |
| Charts | Chart.js |
| Version Control | Git + GitHub |

---

## 📁 Project Structure

---

## ⚙️ Installation & Setup

### 1. Clone the repository
```bash
git clone https://github.com/jaymoh07/digital-paper-trail.git
cd digital-paper-trail
```

### 2. Create and activate virtual environment
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip3 install -r requirements.txt
```

### 4. Run the app
```bash
python3 app.py
```

### 5. Open in browser

---

---

## 📱 Accessing on Your Phone

You can open the app on your phone as long as your phone and computer are on the **same WiFi network**.

### Step 1 — Find your computer's IP address
Run this in your terminal:
```bash
ip addr show | grep "inet " | grep -v 127.0.0.1
```
Look for a number like `192.168.x.x` — that is your local IP address.

### Step 2 — Allow Flask to accept connections from other devices
When starting the app, run this instead of the usual command:
```bash
python3 app.py --host
```
Or edit `app.py` and change the last line to:
```python
app.run(debug=True, port=5000, host='0.0.0.0')
```

### Step 3 — Open on your phone
On your phone's browser, go to:



## 🧪 Running Tests

```bash
python3 test_parser.py
```

All 14 tests should pass.

---

## 📤 How to Export Your Browser History

### Chrome
1. Go to [takeout.google.com](https://takeout.google.com)
2. Deselect all → Select only **Chrome**
3. Under Chrome, select only **BrowserHistory**
4. Download and extract the zip
5. Upload `BrowserHistory.json` to the tool

### Firefox
1. Install the **History Exporter** add-on
2. Export your history as CSV
3. Upload the CSV to the tool

---

## 🔢 How the Privacy Score Works

The score is calculated out of 100 across 5 weighted dimensions:

| Dimension | Max Points | What it measures |
|---|---|---|
| Tracker Ratio | 30 | % of visits captured by ad trackers |
| Sensitive Category Ratio | 25 | Visits to health, finance, crypto sites |
| Unique Tracker Count | 20 | Number of distinct tracker domains |
| Social Media Exposure | 15 | Social media visit frequency |
| Data Broker Domain Hits | 10 | Known data broker domains visited |

| Score Range | Risk Level |
|---|---|
| 0 – 39 | 🟢 Low Risk |
| 40 – 69 | 🟡 Medium Risk |
| 70 – 100 | 🔴 High Risk |

---

## 🕵️ How the Data Broker Profile Works

The profiler analyzes your browsing category patterns to infer:
- Estimated age range
- Gender signal
- Geographic location
- Primary interests
- Purchase intent
- Recommended ad categories
- Data broker market value

This simulates exactly how real data brokers build and sell profiles of internet users without their knowledge or consent.

---

## 📄 License

This project is for academic purposes — **CCS 3353, University Project**.

---

## 👤 Author

**Hamez** — [@jaymoh07](https://github.com/jaymoh07)

---

*No data is ever stored, transmitted, or shared. All analysis happens locally on your machine.*
