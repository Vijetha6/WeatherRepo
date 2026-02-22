# 🌤️ Phase 1: Weather App Debugging Challenge

## 📝 The Scenario
You've just joined a new tech startup as a developer. The previous intern, "Bob", built this weather dashboard and claimed it was "perfect" and "AI-powered" before leaving.

But there's a problem: **It's completely broken.**
- Users in India are seeing snow warnings in summer.
- The temperature readings are completely wrong.
- No matter what city you type, it seems to show the same weather.

**Your Task:**
Fix the bugs to make this a working weather app. You need to make it display the **correct real-time temperature** and give **sensible clothing advice**.

---

## 🔍 What You Need To Fix
Use your debugging skills (and AI assistants) to solve these three main issues:

1.  **The "Sticky" Location**:
    - **Problem**: Typing "Mumbai" or "New York" gives the exact same result.
    - **Goal**: Make the app actually search for the city you typed.

2.  **The API Key Mystery**:
    - **Problem**: The app might crash saying "API Key Missing".
    - **Goal**: Find the missing key hidden somewhere in the project files (Hint: Check the `src/legacy` folder) and get the app running.

3.  **The Temperature Logic**:
    - **Problem**: The app shows crazy high temperatures.
    - **Goal**: Fix the math so it shows normal Celsius values (e.g., `25°C`, `-5°C`).

---

## 🧪 Expected Output (Test Cases)

Once fixed, your app should behave like this:

### Case 1: Hot Weather
| Logic | Expected Output |
| :--- | :--- |
| **Input City** | "Chennai" |
| **Temperature** | `32.0 °C` (Approx. Real-time) |
| **Advice** | "👕 T-Shirt / Light Clothes" |

### Case 2: Cold Weather
| Logic | Expected Output |
| :--- | :--- |
| **Input City** | "London" |
| **Temperature** | `5.0 °C` (Approx. Real-time) |
| **Advice** | "🧥 Heavy Jacket / Coat" |

---

## 🛠️ How to Start

1.  **Install the requirements**:
    ```bash
    pip install -r requirements.txt
    ```
    *(Note: If this fails, read the error message carefully! You might need to add a missing library.)*

2.  **Run the App**:
    ```bash
    streamlit run main.py
    ```

3.  **Debug**:
    - Read the error messages in the terminal.
    - Look at the code in `main.py`.
    - If you get stuck on the API key, look at other files in the project. "Legacy" or "Old" files often contain forgotten secrets.

**Good Luck!**
