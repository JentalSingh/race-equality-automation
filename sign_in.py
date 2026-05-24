import os
import time
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

def execute_race_equality_signin():
    # Freshly .env variables load karne ke liye override lagaya hai
    load_dotenv(override=True)
    
    # 🎯 TARGET LOGIN PORTAL
    login_url = "https://raceequalitymatters.com/jobs/login/"
    
    # .env se dynamic created values read karna
    email = os.getenv("LAST_REGISTERED_EMAIL")
    password = os.getenv("LAST_REGISTERED_PASSWORD")
    
    if not email or not password:
        print("[SIGN-IN]: ERROR - .env file mein taaza email/password nahi mila!")
        print("👉 Pehle dynamic 'race_sign_up.py' run karein fir isko chalayein.")
        return

    print("\n" + "="*50)
    print(f"🚀 [JOBS PORTAL LOGIN]: {email}")
    print("="*50 + "\n")

    with sync_playwright() as p:
        print("[PROCESS]: Launching Browser...")
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        page.set_viewport_size({"width": 1280, "height": 800})

        # ====== STEP 1: DIRECT LOGIN PAGE PORTAL ======
        print(f"[PROCESS]: Opening Direct Jobs Login URL: {login_url}")
        page.goto(login_url, timeout=60000, wait_until="domcontentloaded")
        time.sleep(4)

        # ====== STEP 2: COOKIE BANNER CLEAR ======
        cookie_btn = page.locator("button:has-text('Accept All'), #cookie_action_close_header").first
        if cookie_btn.is_visible():
            cookie_btn.click()
            print("[COOKIE]: Clicked 'Accept All' Successfully.")
            time.sleep(1)

        # ====== STEP 3: EXACT PORTAL FIELD IDENTIFICATION ======
        print("[SIGN-IN]: Locating form elements using user-inspected IDs...")
        
        # WP Job Board input field selectors
        username_field = page.locator("#user_login, input[name='log']").first
        
        # 🟢 FIX: Aapke screenshot ke mutabik exact strict password ID mapping (#user_password)
        password_field = page.locator("#user_password, #user_pass, input[name='pwd']").first
        
        # Submit/Login button configuration
        sign_in_btn = page.locator("input[type='submit'][name='wp-submit'], button:has-text('Login'), .wpjb-form input[type='submit']").first

        # Verification check and dynamic input flow
        if username_field.is_visible() and password_field.is_visible():
            print("[SIGN-IN]: Form elements matched perfectly. Injecting data...")
            
            # Username fill karna
            username_field.fill(email)
            time.sleep(0.5)
            
            # Password fill karna (Ab yeh guarantee fill hoga)
            password_field.fill(password)
            print("[SIGN-IN]: Password injected successfully into #user_password field!")
            time.sleep(0.5)

            print("[SIGN-IN]: Clicking Green 'Login' button physically...")
            sign_in_btn.scroll_into_view_if_needed()
            time.sleep(1)
            
            # Form submission sequence
            sign_in_btn.click(force=True)
            print("[SIGN-IN]: Click executed. Waiting for backend validation and dashboard routing...")
            
            try:
                page.wait_for_load_state("networkidle", timeout=12000)
            except Exception:
                print("[INFO]: Network busy or handling redirect chains...")
            
            time.sleep(6)
        else:
            print("[ERROR]: Login fields layout mismatch or elements hidden!")

        # ====== STEP 4: FINAL PORTAL REDIRECTION CHECK ======
        final_url = page.url
        print(f"[CURRENT URL]: {final_url}")
        
        if "dashboard" in final_url.lower() or "employer" in final_url.lower() or "jobs" in final_url.lower() and "login" not in final_url.lower():
            print("\n" + "="*60)
            print("🚀 🎉 [SUCCESS]: LOGGED IN SUCCESSFULLY TO CORRECT PORTAL AREA! 🎉 🚀")
            print(f"  Landed Dashboard: {final_url}")
            print("="*60 + "\n")
        else:
            print(f"\n⚠️ [ALERT]: Landed URL unexpected: {final_url}")

        print("[INFO]: Script process complete. Keeping browser open for 20 seconds...")
        time.sleep(20)
        browser.close()

if __name__ == "__main__":
    execute_race_equality_signin()