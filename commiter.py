import time
import os
import sys
import subprocess
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from groq import Groq
from rich.console import Console
from rich.panel import Panel
from rich.live import Live
from rich.text import Text
from datetime import datetime
from dotenv import load_dotenv

# --- AYARLAR ---
# DİKKAT: API Anahtarını burada açıkça paylaşmamanı, ortam değişkeni (env) kullanmanı öneririm.
load_dotenv()

# --- AYARLAR ---
# DİKKAT: API Anahtarını burada açıkça paylaşmamanı, ortam değişkeni (env) kullanmanı öneririm.
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MODEL = os.getenv("MODEL", "llama-3.3-70b-versatile")
DEBOUNCE_SECONDS = int(os.getenv("DEBOUNCE_SECONDS", "10"))

# Groq istemcisini anahtar doğrulandıktan sonra oluşturacağız
client = None
console = Console()
last_commit_time = 0

def get_time():
    return datetime.now().strftime("%H:%M:%S")

class GitAutoCommitter(FileSystemEventHandler):
    def on_modified(self, event):
        global last_commit_time
        
        ignored = [".git", ".DS_Store", "commiter.py", "__pycache__", ".zip"]
        if any(x in event.src_path for x in ignored) or event.is_directory:
            return

        if time.time() - last_commit_time < DEBOUNCE_SECONDS:
            return

        console.print(f"\n[bold yellow]⚡ [{get_time()}] Değişiklik Algılandı:[/bold yellow] [cyan]{os.path.basename(event.src_path)}[/cyan]")
        self.process_git_commit()

    def process_git_commit(self):
        global last_commit_time
        
        # 1. Stage İşlemi
        subprocess.run(["git", "add", "."], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        # 2. Diff Alma
        diff_process = subprocess.run(["git", "diff", "--cached"], capture_output=True, text=True)
        diff_content = diff_process.stdout

        if not diff_content.strip():
            return 

        # 3. AI ile Commit Mesajı Oluşturma
        with console.status("[bold green]🤖 Groq AI Commit Mesajı Yazıyor...", spinner="dots12"):
            try:
                chat_completion = client.chat.completions.create(
                    messages=[
                        {
                            "role": "system",
                            "content": "Sen kıdemli bir DevOps uzmanısın. 'git diff' çıktısına bakarak Türkçe, teknik, kısa ve profesyonel bir commit mesajı yaz. Sadece mesajı ver."
                        },
                        {
                            "role": "user",
                            "content": diff_content,
                        }
                    ],
                    model=MODEL,
                    temperature=0.3, 
                )
                commit_msg = chat_completion.choices[0].message.content.strip().replace('"', '')

                # 4. Commit Atma
                subprocess.run(["git", "commit", "-m", commit_msg], stdout=subprocess.DEVNULL)
                
                # 5. Push İşlemi (GitHub'a Gönderme)
                with console.status("[bold blue]🚀 GitHub'a Pushlanıyor...", spinner="earth"):
                    push_res = subprocess.run(["git", "push"], capture_output=True, text=True)
                    
                    if push_res.returncode == 0:
                        push_status = "[bold green]BAŞARILI[/bold green]"
                        push_log = "[dim]GitHub güncellendi.[/dim]"
                    else:
                        push_status = "[bold red]HATA[/bold red]"
                        push_log = f"[red]{push_res.stderr.strip()}[/red]"

                # 6. Başarılı Sonuç Paneli
                console.print(Panel(
                    f"Mesaj: [bold white]{commit_msg}[/bold white]\nPush Durumu: {push_status}\n{push_log}",
                    title=f"[bold green]✅ İŞLEM TAMAMLANDI ({get_time()})",
                    border_style="green",
                    expand=False
                ))
                
                last_commit_time = time.time()
                
            except Exception as e:
                console.print(f"[bold red]❌ HATA:[/bold red] {e}")

if __name__ == "__main__":
    path = "."
    event_handler = GitAutoCommitter()
    observer = Observer()
    observer.schedule(event_handler, path, recursive=True)
    observer.start()
    
    console.clear()
    console.print(Panel.fit(
        "[bold cyan]GROQ AI AUTO-COMMITTER v2.1[/bold cyan]\n"
        "[dim]Siz kod yazın, o otomatik commit ve push atsın.[/dim]\n"
        f"[yellow]İzlenen Dizin:[/yellow] {os.getcwd()}\n"
        f"[yellow]Model:[/yellow] {MODEL}",
        border_style="blue"
    ))
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        console.print("[bold red]\n🛑 Sistem Durduruldu.[/bold red]")
    observer.join()