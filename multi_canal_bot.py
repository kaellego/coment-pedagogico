import time
import random
import os
import threading
from playwright.sync_api import sync_playwright
from ai_engine import GeradorManual

class CanalPontuacaoBot:
    def __init__(self, usuario, senha, browser_type):
        self.gerador = GeradorManual()
        self.usuario = usuario
        self.senha = senha
        self.browser_type = browser_type # 'chromium', 'firefox' ou 'msedge'
        self.nome_usuario = "WELLINGTON SOARES DE MORAES" 
        self.session_file = f"sessao_canal_{browser_type}.json"
        # URL do canal alvo
        self.url_canal = "https://semanapedagogica.cadernovirtual.com.br/aluno/canais/11/81"

    def apagar_meu_comentario(self, page):
        try:
            # Espera o feed atualizar
            time.sleep(4) 
            
            # Localiza o container do seu comentário e busca a lixeira
            meu_box = page.locator("div").filter(has_text=self.nome_usuario).last
            botao_lixeira = meu_box.locator('button:has([data-testid="DeleteForeverIcon"])')
            
            if botao_lixeira.is_visible(timeout=5000):
                botao_lixeira.scroll_into_view_if_needed()
                botao_lixeira.click(force=True)
                
                # Clica no botão 'Apagar' do modal de confirmação
                btn_confirmar = page.locator('button:has-text("Apagar")').last
                btn_confirmar.wait_for(state="visible", timeout=3000)
                btn_confirmar.click()
                print(f"✅ [{self.browser_type.upper()}] Comentário apagado.")
            else:
                print(f"⚠️ [{self.browser_type.upper()}] Botão de apagar não visualizado.")
        except Exception as e:
            page.keyboard.press("Escape")

    def realizar_comentario(self, page):
        try:
            editor_selector = ".ql-editor"
            page.wait_for_selector(editor_selector, timeout=10000)
            
            msg = self.gerador.obter_comentario("GERAL")
            
            # Injeção rápida de texto
            js_code = """
            (args) => {
                const el = document.querySelector(args.sel);
                if (el) {
                    el.innerHTML = "<p>" + args.texto + "</p>";
                    el.dispatchEvent(new Event('input', { bubbles: true }));
                }
            }
            """
            page.evaluate(js_code, {"sel": editor_selector, "texto": msg})
            
            # Ativa o botão de envio
            page.focus(editor_selector)
            page.keyboard.press("Space") 
            time.sleep(1)
            
            # Enviar
            page.locator('button:has-text("Enviar")').click(force=True)
            print(f"🚀 [{self.browser_type.upper()}] Postado: {msg[:30]}...")
            
            # TENTA APAGAR
            self.apagar_meu_comentario(page)

        except Exception as e:
            print(f"⚠️ [{self.browser_type.upper()}] Erro no envio: {e}")
            page.reload()

    def rodar(self, total=50):
        # Atrasos escalonados para o login inicial não dar conflito
        if self.browser_type == "firefox": time.sleep(12)
        if self.browser_type == "msedge": time.sleep(24)

        with sync_playwright() as p:
            # Seleção de Motor
            if self.browser_type == "msedge":
                browser = p.chromium.launch(headless=False, channel="msedge")
            elif self.browser_type == "firefox":
                browser = p.firefox.launch(headless=False)
            else:
                browser = p.chromium.launch(headless=False)
            
            if os.path.exists(self.session_file):
                context = browser.new_context(storage_state=self.session_file)
            else:
                context = browser.new_context()

            page = context.new_page()
            context.set_default_timeout(60000)

            try:
                page.goto(self.url_canal, wait_until="domcontentloaded")
                time.sleep(5)

                if "canais" not in page.url:
                    print(f"🔑 [{self.browser_type.upper()}] Realizando login...")
                    page.goto("https://semanapedagogica.cadernovirtual.com.br/aluno/")
                    page.locator('input').first.fill(self.usuario)
                    page.locator('input[type="password"]').fill(self.senha)
                    page.click('button:has-text("Entrar")')
                    page.wait_for_url("**/canais/**", timeout=60000)
                    context.storage_state(path=self.session_file)

                for i in range(total):
                    print(f"\n[{self.browser_type.upper()}] Moeda {i+1}/{total}")
                    page.evaluate("window.scrollTo(0, 600)")
                    self.realizar_comentario(page)
                    time.sleep(random.randint(2, 5))

            finally:
                browser.close()

# Função para disparar cada navegador
def iniciar_instancia(user, password, b_type):
    bot = CanalPontuacaoBot(user, password, b_type)
    bot.rodar(total=100)

if __name__ == "__main__":
    USUARIO = "75359006153"
    SENHA = "123"

    # Criando as 3 Threads (Chrome, Firefox, Edge)
    threads = [
        threading.Thread(target=iniciar_instancia, args=(USUARIO, SENHA, "chromium")),
        threading.Thread(target=iniciar_instancia, args=(USUARIO, SENHA, "firefox")),
        threading.Thread(target=iniciar_instancia, args=(USUARIO, SENHA, "msedge"))
    ]

    print("🔥 Iniciando Maratona Tripla em Canais de Palestrantes...")
    for t in threads: t.start()
    for t in threads: t.join()