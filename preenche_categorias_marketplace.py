from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
import time

CANAIS_ML = {
    192: "MELI Classic AUTO_MIX",
    189: "MELI Premium AUTO_MIX",
    155: "MELI Classic Garagem Online",
    159: "MELI Premium Garagem Online",
    191: "MELI Classic Garagem Tunning",
    188: "MELI Premium Garagem Tunning",
    193: "MELI Classic Sound Life",
    190: "MELI Premium Sound Life",
}

def _wait_modal_close(wait):
    try:
        wait.until(EC.invisibility_of_element_located((By.ID, "modalCatDados")))
    except:
        # fallback leve
        time.sleep(1.0)

def _set_field(wait, by_name, value, label_log):
    try:
        el = wait.until(EC.presence_of_element_located((By.NAME, by_name)))
        # tenta Select
        try:
            Select(el).select_by_value(str(value))
        except:
            # fallback send_keys
            try:
                el.clear()
            except:
                pass
            el.send_keys(str(value))
        print(f"✅ {label_log}: {value}")
        return True
    except Exception as e:
        print(f"⚠️ Falha ao setar {label_log}: {e}")
        return False

def preencher_categoria_marketplace_modal(driver, wait, produto_id, categoria_str, log_path, canal_id, canal_nome):
    categorias = [c.strip() for c in categoria_str.split(">")]

    try:
        # Abrir modal do canal
        btn_categoria = wait.until(EC.element_to_be_clickable(
            (By.XPATH, f'//button[contains(@onclick, "alterarCat({canal_id}")]')
        ))
        btn_categoria.click()
        print(f"📂 Modal de categoria aberto para {canal_nome} ({canal_id}).")

        # Selecionar manualmente
        btn_manual = wait.until(EC.element_to_be_clickable(
            (By.XPATH, '//button[contains(text(), "Selecionar manualmente")]')
        ))
        btn_manual.click()
        print("✅ Botão 'Selecionar manualmente' clicado.")
        wait.until(EC.presence_of_element_located((By.ID, "catManual1")))

        # Percorrer árvore
        for nivel, categoria in enumerate(categorias, start=1):
            container_id = f"catManual{nivel}"
            wait.until(EC.presence_of_element_located((By.ID, container_id)))
            link_xpath = (
                f'//div[@id="{container_id}"]//a[contains(@onclick, "{canal_id}") '
                f'and contains(text(), "{categoria}")]'
            )
            link = wait.until(EC.element_to_be_clickable((By.XPATH, link_xpath)))
            link.click()
            print(f"📂 Categoria selecionada: {categoria}")

            if nivel < len(categorias):
                next_container = f"catManual{nivel+1}"
                wait.until(EC.presence_of_element_located((By.ID, next_container)))
            time.sleep(0.3)

        # Salvar categoria no modal
        btn_salvar = wait.until(EC.element_to_be_clickable(
            (By.XPATH, '//button[@onclick="salvarCat();"]')
        ))
        btn_salvar.click()
        _wait_modal_close(wait)  # ⬅️ garantir que o overlay sumiu
        print(f"✅ Categoria do canal {canal_id} salva e modal fechado.")

        with open(log_path, "a", encoding="utf-8") as log:
            log.write(f"{produto_id} - {canal_nome} ({canal_id}) - Categoria aplicada: {categoria_str}\n")

        return True

    except Exception as e:
        erro = f"Erro ao preencher categoria do canal {canal_id}: {e}"
        print(f"⚠️ {erro}")
        try:
            # fecha se estiver aberto
            driver.find_element(By.XPATH, '//button[@data-dismiss="modal"]').click()
        except:
            pass
        with open(log_path, "a", encoding="utf-8") as log:
            log.write(f"{produto_id} - {canal_nome} ({canal_id}) - ERRO: {erro}\n")
        return False

def preencher_categorias_marketplace(driver, wait, produto_id, categoria_str, log_path, excecoes=None):
    if excecoes is None:
        excecoes = []

    try:
        # Ir para aba "Canais de venda"
        aba = wait.until(EC.element_to_be_clickable((By.XPATH, '//a[@href="#marketplaces"]')))
        aba.click()
        print("🛒 Aba 'Canais de venda' aberta.")
        time.sleep(0.5)

        for canal_id, canal_nome in CANAIS_ML.items():
            if canal_id in excecoes:
                print(f"⏭️ Canal {canal_nome} ({canal_id}) pulado (exceção).")
                continue

            print(f"➡️ Processando canal: {canal_nome} ({canal_id})")

            # Verificar checkbox + vínculo
            try:
                checkbox = wait.until(EC.presence_of_element_located((By.NAME, f"prodMarketplace{canal_id}")))
            except:
                print(f"⚠️ Canal {canal_nome} não encontrado na página.")
                continue

            label = driver.find_element(By.ID, f"labelMktAutomatico{canal_id}").text.strip()
            if label != "(NÃO VINCULADO)" and label.startswith("MLB"):
                print(f"✅ Já vinculado ({label}). Pulando categoria, preenchendo campos extras.")
            else:
                # Marca o canal (ativa os campos)
                if not checkbox.is_selected():
                    checkbox.click()
                    print(f"☑️ Checkbox marcado para {canal_nome}.")

                # Preenche categoria via modal
                ok_cat = preencher_categoria_marketplace_modal(
                    driver, wait, produto_id, categoria_str, log_path, canal_id, canal_nome
                )
                if not ok_cat:
                    continue

            # ===== Campos extras (fora do modal) =====
            # Após salvar categoria, garantir que nenhum modal esteja aberto
            _wait_modal_close(wait)

            # Forma de envio
            _set_field(wait, f"prodShippingMethod{canal_id}", "MERCADOENVIOS", f"{canal_nome} - Forma de envio")
            # Tipo de frete
            _set_field(wait, f"prodFreightType{canal_id}", "COLETA", f"{canal_nome} - Tipo de frete")
            # MShops
            _set_field(wait, f"prodListaMShops{canal_id}", "1", f"{canal_nome} - MShops")
            # Lista de preço
            _set_field(wait, f"prodListaPrecoMkt{canal_id}", "112" if "Classic" in canal_nome else "110",
                      f"{canal_nome} - Lista de preço")
            # Lista de preço MShops
            _set_field(wait, f"prodListaPrecoMShopsMkt{canal_id}", "112" if "Classic" in canal_nome else "110",
                      f"{canal_nome} - Lista de preço MShops")

        return True

    except Exception as e:
        erro = f"Erro geral no preenchimento marketplace: {e}"
        print(f"⚠️ {erro}")
        with open(log_path, "a", encoding="utf-8") as log:
            log.write(f"{produto_id} - MARKETPLACE - ERRO GERAL: {erro}\n")
        return False
