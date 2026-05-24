import os
import time
import random
import string
import requests
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

load_dotenv()

def generate_random_string(length=7):
    return ''.join(random.choices(string.ascii_lowercase, k=length))

def solve_recaptcha_via_api(site_key, page_url):
    api_key = os.getenv("TWOCAPTCHA_API_KEY")
    if not api_key:
        print("[CAPTCHA_API]: ERROR - 'TWOCAPTCHA_API_KEY' missing inside .env file!")
        return None
        
    print("[CAPTCHA_API]: Request sending to 2Captcha server...")
    submit_url = f"https://2captcha.com/in.php?key={api_key}&method=userrecaptcha&googlekey={site_key}&pageurl={page_url}&json=1"
    
    try:
        response = requests.get(submit_url).json()
    except Exception as e:
        print(f"[CAPTCHA_API]: Network error: {str(e)}")
        return None
        
    if response.get("status") != 1:
        print(f"[CAPTCHA_API]: API Error -> {response.get('request')}")
        return None
        
    request_id = response.get("request")
    poll_url = f"https://2captcha.com/res.php?key={api_key}&action=get&id={request_id}&json=1"
    
    print("[CAPTCHA_API]: Waiting for solution from 2Captcha worker...")
    while True:
        time.sleep(5)
        try:
            result = requests.get(poll_url).json()
        except Exception:
            continue
            
        if result.get("status") == 1:
            print("[CAPTCHA_API]: Success! Captcha token received.")
            return result.get("request")
        elif result.get("request") == "CAPCHA_NOT_READY":
            print("[CAPTCHA_API]: Captcha is solving... waiting 5 seconds.")
            continue
        else:
            print(f"[CAPTCHA_API]: Failed -> {result.get('request')}")
            return None

def execute_race_equality_signup():
    company_name = f"{generate_random_string(6).capitalize()} Ltd"
    # Auto-generate dynamic email aur password har run ke liye
    email = f"employer.{generate_random_string(5)}.{random.randint(100, 999)}@gmail.com"
    password = f"SecurePass_{random.randint(100, 999)}!"
    target_url = "https://raceequalitymatters.com/jobs/employer-registration/"

    with sync_playwright() as p:
        print("[RACE_EQUALITY]: Launching Browser...")
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        page.set_viewport_size({"width": 1280, "height": 800})

        print("[RACE_EQUALITY]: Opening webpage...")
        page.goto(target_url, timeout=60000, wait_until="domcontentloaded")
        time.sleep(3)

        cookie_accept_btn = page.locator("button:has-text('Accept All'), #cookie_action_close_header").first
        if cookie_accept_btn.is_visible():
            cookie_accept_btn.click()
            time.sleep(1)

        print("[RACE_EQUALITY]: Filling forms using user-inspected IDs...")

        password_field = page.locator("#user_password").first
        password_field.wait_for(state="visible", timeout=15000)
        password_field.fill(password)
        time.sleep(0.4)

        confirm_password_field = page.locator("#user_password2").first
        confirm_password_field.fill(password)
        time.sleep(0.4)

        company_email_field = page.locator("#user_email").first
        company_email_field.fill(email)
        time.sleep(0.4)

        company_name_field = page.locator("#company_name").first
        company_name_field.fill(company_name)
        time.sleep(0.5)

        register_button = page.locator("input[type='submit'][value='Register'], #wpjb_submit").first
        register_button.scroll_into_view_if_needed()
        time.sleep(2)

        captcha_iframe = page.locator("iframe[src*='recaptcha/api2/anchor']").first
        if captcha_iframe.is_visible():
            src_attr = captcha_iframe.get_attribute("src")
            site_key = src_attr.split("k=")[1].split("&")[0]
            token = solve_recaptcha_via_api(site_key, target_url)
            
            if token:
                print("[RACE_EQUALITY]: Injecting token safely...")
                try:
                    page.evaluate("""
                        (tokenValue) => {
                            const textarea = document.getElementById("g-recaptcha-response");
                            if (textarea) {
                                textarea.innerHTML = tokenValue;
                                textarea.value = tokenValue;
                            }
                        }
                    """, token)
                except Exception as eval_err:
                    print(f"[RACE_EQUALITY]: Token injection fallback trace: {str(eval_err)}")
                time.sleep(2)

        print("[RACE_EQUALITY]: Clicking Register button...")
        register_button.click(force=True)

        print("[RACE_EQUALITY]: Done! Waiting to see the landing URL...")
        time.sleep(12)

        final_url = page.url
        print(f"[RACE_EQUALITY]: Final Page URL: {final_url}")
        
        if "dashboard" in final_url.lower() or "employer" in final_url.lower():
            print("\n" + "="*60)
            print("🚀 🎉 [SUCCESS]: ACCOUNT CREATED SUCCESSFULLY! 🎉 🚀")
            print("="*60)
            print(f"  Generated Email : {email}")
            print("="*60 + "\n")
            
            # 🟢 AUTO-UPDATE SYSTEM FOR .ENV
            env_file_path = os.path.join(os.getcwd(), '.env')
            
            lines = []
            if os.path.exists(env_file_path):
                with open(env_file_path, 'r') as f:
                    lines = f.readlines()
            
            # Purani keys ko nikal kar clean list banana taaki duplicacy na ho
            new_lines = []
            for line in lines:
                if not line.startswith("LAST_REGISTERED_EMAIL") and not line.startswith("LAST_REGISTERED_PASSWORD"):
                    new_lines.append(line)
                    
            # Taaza credentials ko append karna
            new_lines.append(f"LAST_REGISTERED_EMAIL={email}\n")
            new_lines.append(f"LAST_REGISTERED_PASSWORD={password}\n")
            
            with open(env_file_path, 'w') as f:
                f.writelines(new_lines)
                
            print("[ENV_UPDATER]: Latest credentials saved to .env file successfully!")
        else:
            print(f"\n⚠️ [WARNING]: Landing URL unusual: {final_url}")

        browser.close()

if __name__ == "__main__":
    execute_race_equality_signup()