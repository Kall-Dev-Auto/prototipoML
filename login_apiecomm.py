
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def fazer_login(driver, wait):
    print("🌐 Acessando tela de login...")
    driver.get("https://app.apiecomm.com.br")

    try:
        wait.until(EC.presence_of_element_located((By.ID, "loginEmail"))).send_keys("sac@automixonline.com.br")
        driver.find_element(By.ID, "loginSenha").send_keys("Victor@1234")
        driver.find_element(By.XPATH, '//button[contains(text(), "Entrar")]').click()
        print("🔐 Login enviado")
        wait.until(EC.url_contains("/Portal.php"))
    except Exception as e:
        print("⚠️ Erro ao realizar login:", e)
        driver.quit()
        exit()
