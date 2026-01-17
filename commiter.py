"""
GROQ AI Auto-Committer v3.0
============================
Advanced auto-commit and push tool with AI-powered commit messages.
"""

import time
import os
import sys
import subprocess
import json
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from groq import Groq
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm, IntPrompt
from rich.table import Table
from datetime import datetime
from dotenv import load_dotenv
import fnmatch

# --- CONFIG ---
# Script'in bulunduğu klasör (her zaman ~/Desktop/dependencies)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_FILE = os.path.join(SCRIPT_DIR, ".env")
STATS_FILE = os.path.join(SCRIPT_DIR, ".commit_stats.json")

console = Console()
last_commit_time = 0

# Default ignored files
DEFAULT_IGNORE = [".git", ".DS_Store", "commiter.py", "__pycache__", ".zip", ".pyc", ".env", ".commit_stats.json"]

# Translations
TEXTS = {
    "tr": {
        "welcome": "🎉 GROQ AI Auto-Committer'a Hoş Geldiniz!",
        "wizard_subtitle": "Bu sihirbaz, aracı sizin için yapılandıracak.\nKurulum tamamlandıktan sonra .env dosyasından ayarları değiştirebilirsiniz.",
        "wizard_title": "✨ İlk Kurulum Sihirbazı",
        "step": "ADIM",
        "api_key_title": "GROQ API Anahtarı",
        "api_key_desc": "Groq API anahtarınızı https://console.groq.com adresinden alabilirsiniz.",
        "existing_key_found": "✓ Mevcut anahtar bulundu",
        "use_existing": "Bu anahtarı kullanmak ister misiniz?",
        "new_api_key": "Yeni API anahtarı",
        "api_key": "GROQ API anahtarı",
        "lang_title": "Commit Mesajı Dili",
        "lang_desc": "AI tarafından üretilen commit mesajlarının dili.",
        "model_title": "AI Model Seçimi",
        "model_desc": "Commit mesajları için kullanılacak AI modeli.",
        "recommended": "Önerilen",
        "fast": "Hızlı",
        "your_choice": "Seçiminiz",
        "debounce_title": "Bekleme Süresi (Debounce)",
        "debounce_desc": "Ardışık commit'ler arasındaki minimum bekleme süresi (saniye).\nÇok küçük değerler gereksiz commit'lere neden olabilir.",
        "debounce_prompt": "Bekleme süresi (saniye)",
        "branch_title": "Branch Koruması",
        "branch_desc": "Bu branch'larda otomatik commit engellenir.",
        "enable_protection": "Branch korumasını etkinleştirmek ister misiniz?",
        "protected_branches": "Korunacak branch'ler (virgülle ayırın)",
        "confirm_title": "Commit Onayı",
        "confirm_desc": "Her commit öncesi onay istensin mi?",
        "require_confirm": "Commit öncesi onay istensin mi?",
        "setup_complete": "✅ Kurulum Tamamlandı!",
        "config_summary": "Yapılandırma Özeti:",
        "lang": "Dil",
        "model": "Model",
        "wait": "Bekleme",
        "seconds": "saniye",
        "protected": "Korunan Branch'ler",
        "none": "Yok",
        "confirm_required": "Onay Gerekli",
        "yes": "Evet",
        "no": "Hayır",
        "change_settings": "Ayarları değiştirmek için .env dosyasını düzenleyin",
        "or_run": "veya:",
        "setup_success": "🎊 Kurulum Başarılı",
        "start_now": "Şimdi izlemeye başlamak ister misiniz?",
        "restart_hint": "Tekrar başlatmak için:",
        "watching_dir": "İzlenen Dizin",
        "active_branch": "Aktif Branch",
        "workspace": "📂 Çalışma Alanı",
        "active_config": "⚙️ Aktif Yapılandırma",
        "stats_title": "📊 Commit İstatistikleri",
        "total_commits": "🔢 Toplam Commit",
        "today": "📅 Bugün",
        "this_week": "📆 Bu Hafta",
        "tip": "💡 İpucu:",
        "change_settings_cmd": "Ayarları değiştirmek için",
        "or_edit_env": "Veya direkt .env dosyasını düzenleyin",
        "waiting": "👀 Değişiklikler bekleniyor...",
        "stop_hint": "Ctrl+C ile durdur",
        "stopped": "🛑 Sistem Durduruldu",
        "change_detected": "⚡ Değişiklik Algılandı:",
        "protected_branch_warning": "⚠️ KORUNMUŞ BRANCH!",
        "protected_branch_msg": "korumalıdır.\nBaşka bir branch'a geçin veya .env'den PROTECTED_BRANCHES ayarını değiştirin.",
        "ai_writing": "🤖 Groq AI Commit Mesajı Yazıyor...",
        "dry_run_mode": "DRY-RUN MODU",
        "commit_msg": "Commit Mesajı",
        "no_real_commit": "Gerçek commit yapılmadı. Değişiklikler unstage edildi.",
        "preview": "🔍 Önizleme",
        "suggested_msg": "📝 Önerilen Commit Mesajı:",
        "confirm_commit": "Bu commit'i yapmak istiyor musunuz?",
        "commit_cancelled": "Commit iptal edildi.",
        "pushing": "🚀 GitHub'a Pushlanıyor...",
        "push_success": "✅ BAŞARILI",
        "push_failed": "❌ HATA",
        "github_updated": "GitHub güncellendi.",
        "message": "Mesaj",
        "push": "Push",
        "commit_success": "✅ Commit Başarılı",
        "commit": "commit",
        "error": "❌ HATA:",
        "api_key_missing": "GROQ_API_KEY bulunamadı!",
        "complete_setup": "Lütfen kurulumu tamamlayın:",
        "settings_menu": "⚙️ Ayarlar Menüsü",
        "settings_desc": "Ayarlarınızı buradan yönetebilirsiniz.\nNot: Değişiklikler .env dosyasına kaydedilir.",
        "change_lang": "🌐 Dil Değiştir",
        "current": "Şu an",
        "change_model": "🤖 Model Değiştir",
        "change_debounce": "⏱️ Bekleme Süresi",
        "change_protection": "🔒 Branch Koruması",
        "change_confirm": "✅ Commit Onayı",
        "change_dryrun": "🔍 Dry-Run Modu",
        "show_stats": "📊 İstatistikleri Göster",
        "redo_setup": "🔄 Kurulumu Yeniden Yap",
        "go_back": "← Geri Dön ve İzlemeyi Başlat",
        "on": "Açık",
        "off": "Kapalı",
        "lang_changed": "✓ Dil değiştirildi:",
        "confirm_changed": "✓ Commit onayı:",
        "dryrun_changed": "✓ Dry-Run modu:",
        "new_debounce": "Yeni bekleme süresi (saniye)",
        "branches_prompt": "Korunacak branch'ler (virgülle ayırın, boş bırakın kapatmak için)",
        "press_enter": "Devam etmek için Enter'a basın",
        "confirm_redo": "Kurulumu yeniden yapmak istediğinize emin misiniz?",
        "active": "✅ Aktif",
        "inactive": "❌ Kapalı",
        "required": "✅ Gerekli",
    },
    "en": {
        "welcome": "🎉 Welcome to GROQ AI Auto-Committer!",
        "wizard_subtitle": "This wizard will configure the tool for you.\nAfter setup, you can change settings in the .env file.",
        "wizard_title": "✨ First Time Setup Wizard",
        "step": "STEP",
        "api_key_title": "GROQ API Key",
        "api_key_desc": "Get your Groq API key from https://console.groq.com",
        "existing_key_found": "✓ Existing key found",
        "use_existing": "Would you like to use this key?",
        "new_api_key": "New API key",
        "api_key": "GROQ API key",
        "lang_title": "Commit Message Language",
        "lang_desc": "Language for AI-generated commit messages.",
        "model_title": "AI Model Selection",
        "model_desc": "AI model to use for commit messages.",
        "recommended": "Recommended",
        "fast": "Fast",
        "your_choice": "Your choice",
        "debounce_title": "Debounce Time",
        "debounce_desc": "Minimum time between consecutive commits (seconds).\nToo small values may cause unnecessary commits.",
        "debounce_prompt": "Debounce time (seconds)",
        "branch_title": "Branch Protection",
        "branch_desc": "Automatic commits will be blocked on these branches.",
        "enable_protection": "Do you want to enable branch protection?",
        "protected_branches": "Branches to protect (comma separated)",
        "confirm_title": "Commit Confirmation",
        "confirm_desc": "Ask for confirmation before each commit?",
        "require_confirm": "Require confirmation before commit?",
        "setup_complete": "✅ Setup Complete!",
        "config_summary": "Configuration Summary:",
        "lang": "Language",
        "model": "Model",
        "wait": "Debounce",
        "seconds": "seconds",
        "protected": "Protected Branches",
        "none": "None",
        "confirm_required": "Confirmation Required",
        "yes": "Yes",
        "no": "No",
        "change_settings": "To change settings, edit the .env file",
        "or_run": "or run:",
        "setup_success": "🎊 Setup Successful",
        "start_now": "Do you want to start watching now?",
        "restart_hint": "To restart:",
        "watching_dir": "Watching Directory",
        "active_branch": "Active Branch",
        "workspace": "📂 Workspace",
        "active_config": "⚙️ Active Configuration",
        "stats_title": "📊 Commit Statistics",
        "total_commits": "🔢 Total Commits",
        "today": "📅 Today",
        "this_week": "📆 This Week",
        "tip": "💡 Tip:",
        "change_settings_cmd": "To change settings:",
        "or_edit_env": "Or directly edit the .env file",
        "waiting": "👀 Waiting for changes...",
        "stop_hint": "Press Ctrl+C to stop",
        "stopped": "🛑 System Stopped",
        "change_detected": "⚡ Change Detected:",
        "protected_branch_warning": "⚠️ PROTECTED BRANCH!",
        "protected_branch_msg": "is protected.\nSwitch to another branch or change PROTECTED_BRANCHES in .env.",
        "ai_writing": "🤖 Groq AI is writing commit message...",
        "dry_run_mode": "DRY-RUN MODE",
        "commit_msg": "Commit Message",
        "no_real_commit": "No real commit made. Changes were unstaged.",
        "preview": "🔍 Preview",
        "suggested_msg": "📝 Suggested Commit Message:",
        "confirm_commit": "Do you want to make this commit?",
        "commit_cancelled": "Commit cancelled.",
        "pushing": "🚀 Pushing to GitHub...",
        "push_success": "✅ SUCCESS",
        "push_failed": "❌ ERROR",
        "github_updated": "GitHub updated.",
        "message": "Message",
        "push": "Push",
        "commit_success": "✅ Commit Successful",
        "commit": "commit",
        "error": "❌ ERROR:",
        "api_key_missing": "GROQ_API_KEY not found!",
        "complete_setup": "Please complete the setup:",
        "settings_menu": "⚙️ Settings Menu",
        "settings_desc": "Manage your settings here.\nNote: Changes are saved to the .env file.",
        "change_lang": "🌐 Change Language",
        "current": "Current",
        "change_model": "🤖 Change Model",
        "change_debounce": "⏱️ Debounce Time",
        "change_protection": "🔒 Branch Protection",
        "change_confirm": "✅ Commit Confirmation",
        "change_dryrun": "🔍 Dry-Run Mode",
        "show_stats": "📊 Show Statistics",
        "redo_setup": "🔄 Redo Setup",
        "go_back": "← Go Back and Start Watching",
        "on": "On",
        "off": "Off",
        "lang_changed": "✓ Language changed:",
        "confirm_changed": "✓ Commit confirmation:",
        "dryrun_changed": "✓ Dry-Run mode:",
        "new_debounce": "New debounce time (seconds)",
        "branches_prompt": "Branches to protect (comma separated, leave empty to disable)",
        "press_enter": "Press Enter to continue",
        "confirm_redo": "Are you sure you want to redo the setup?",
        "active": "✅ Active",
        "inactive": "❌ Off",
        "required": "✅ Required",
    }
}

# Current language (will be set during setup or from config)
current_lang = "en"


def t(key):
    """Get translated text."""
    return TEXTS.get(current_lang, TEXTS["en"]).get(key, key)


def get_time():
    """Format current time."""
    return datetime.now().strftime("%H:%M:%S")


def get_date():
    """Format current date."""
    return datetime.now().strftime("%Y-%m-%d")


def clear_screen():
    """Clear screen."""
    console.clear()


def print_banner():
    """Show title banner."""
    banner = """
[bold cyan]
   ██████╗ ██████╗  ██████╗  ██████╗      █████╗ ██╗
  ██╔════╝ ██╔══██╗██╔═══██╗██╔═══██╗    ██╔══██╗██║
  ██║  ███╗██████╔╝██║   ██║██║   ██║    ███████║██║
  ██║   ██║██╔══██╗██║   ██║██║▄▄ ██║    ██╔══██║██║
  ╚██████╔╝██║  ██║╚██████╔╝╚██████╔╝    ██║  ██║██║
   ╚═════╝ ╚═╝  ╚═╝ ╚═════╝  ╚══▀▀═╝     ╚═╝  ╚═╝╚═╝
           [bold white]AUTO-COMMITTER v3.0[/bold white]
[/bold cyan]
    """
    console.print(banner)


def is_first_run():
    """Check if this is the first run."""
    if not os.path.exists(ENV_FILE):
        return True
    load_dotenv(ENV_FILE)
    return os.getenv("SETUP_COMPLETE") != "true"


def load_config():
    """Load configuration from .env."""
    global current_lang
    load_dotenv(ENV_FILE, override=True)
    current_lang = os.getenv("COMMIT_LANGUAGE", "en")
    return {
        "api_key": os.getenv("GROQ_API_KEY", ""),
        "language": os.getenv("COMMIT_LANGUAGE", "en"),
        "model": os.getenv("MODEL", "llama-3.3-70b-versatile"),
        "debounce_seconds": int(os.getenv("DEBOUNCE_SECONDS", "10")),
        "protected_branches": [b.strip() for b in os.getenv("PROTECTED_BRANCHES", "main,master").split(",") if b.strip()],
        "require_confirmation": os.getenv("REQUIRE_CONFIRMATION", "false").lower() == "true",
        "dry_run": os.getenv("DRY_RUN", "false").lower() == "true",
        "custom_ignore": [i.strip() for i in os.getenv("CUSTOM_IGNORE", "").split(",") if i.strip()],
    }


def save_config(config):
    """Save configuration to .env."""
    env_content = f"""# ╔═══════════════════════════════════════════════════════════════╗
# ║         GROQ AI AUTO-COMMITTER CONFIGURATION                  ║
# ║         This file was auto-generated.                         ║
# ╚═══════════════════════════════════════════════════════════════╝

# ─────────────────────────────────────────────────────────────────
# API SETTINGS
# ─────────────────────────────────────────────────────────────────
# Your Groq API key (get it from https://console.groq.com)
GROQ_API_KEY={config['api_key']}

# AI model to use
# Options: llama-3.3-70b-versatile, llama-3.1-8b-instant, mixtral-8x7b-32768, gemma2-9b-it
MODEL={config['model']}

# ─────────────────────────────────────────────────────────────────
# COMMIT SETTINGS
# ─────────────────────────────────────────────────────────────────
# Commit message language (tr = Turkish, en = English)
COMMIT_LANGUAGE={config['language']}

# Minimum time between consecutive commits (seconds)
DEBOUNCE_SECONDS={config['debounce_seconds']}

# Require confirmation before each commit (true/false)
REQUIRE_CONFIRMATION={str(config['require_confirmation']).lower()}

# Dry-run mode - preview without making real commits (true/false)
DRY_RUN={str(config.get('dry_run', False)).lower()}

# ─────────────────────────────────────────────────────────────────
# SECURITY SETTINGS
# ─────────────────────────────────────────────────────────────────
# Protected branches (comma separated) - auto-commit is blocked on these
PROTECTED_BRANCHES={','.join(config['protected_branches'])}

# Custom files/folders to ignore (comma separated)
CUSTOM_IGNORE={','.join(config.get('custom_ignore', []))}

# ─────────────────────────────────────────────────────────────────
# SYSTEM (DO NOT CHANGE)
# ─────────────────────────────────────────────────────────────────
SETUP_COMPLETE=true
"""
    
    with open(ENV_FILE, "w") as f:
        f.write(env_content)


def get_current_branch():
    """Get current branch name."""
    result = subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True)
    return result.stdout.strip()


def is_protected_branch(config):
    """Check if current branch is protected."""
    current = get_current_branch()
    return current in config.get("protected_branches", [])


def should_ignore(path, config):
    """Check if file should be ignored."""
    custom_ignore = config.get("custom_ignore", [])
    all_ignore = DEFAULT_IGNORE + custom_ignore
    for pattern in all_ignore:
        if pattern and (pattern in path or fnmatch.fnmatch(os.path.basename(path), pattern)):
            return True
    return False


def load_stats():
    """Load commit statistics."""
    if os.path.exists(STATS_FILE):
        try:
            with open(STATS_FILE, "r") as f:
                return json.load(f)
        except:
            pass
    return {"total": 0, "daily": {}, "weekly": {}}


def save_stats(stats):
    """Save commit statistics."""
    with open(STATS_FILE, "w") as f:
        json.dump(stats, f, indent=2)


def update_stats():
    """Update statistics."""
    stats = load_stats()
    today = get_date()
    week = datetime.now().strftime("%Y-W%W")
    
    stats["total"] += 1
    stats["daily"][today] = stats["daily"].get(today, 0) + 1
    stats["weekly"][week] = stats["weekly"].get(week, 0) + 1
    
    save_stats(stats)
    return stats


def show_stats():
    """Show statistics."""
    stats = load_stats()
    today = get_date()
    week = datetime.now().strftime("%Y-W%W")
    
    table = Table(title=t("stats_title"), border_style="cyan", show_header=True)
    table.add_column("Metric" if current_lang == "en" else "Metrik", style="bold yellow", justify="left")
    table.add_column("Value" if current_lang == "en" else "Değer", style="bold green", justify="center")
    
    table.add_row(t("total_commits"), str(stats.get("total", 0)))
    table.add_row(t("today"), str(stats.get("daily", {}).get(today, 0)))
    table.add_row(t("this_week"), str(stats.get("weekly", {}).get(week, 0)))
    
    console.print(table)


def get_commit_prompt(language):
    """Get commit prompt based on language."""
    if language == "en":
        return "You are a senior DevOps engineer. Based on the 'git diff' output, write a short, technical, and professional commit message in English. Only provide the message, no quotes."
    else:
        return "Sen kıdemli bir DevOps uzmanısın. 'git diff' çıktısına bakarak Türkçe, teknik, kısa ve profesyonel bir commit mesajı yaz. Sadece mesajı ver, tırnak kullanma."


def run_setup_wizard():
    """Run the first-time setup wizard."""
    global current_lang
    
    clear_screen()
    print_banner()
    
    # STEP 1: Language Selection FIRST!
    console.print(Panel(
        "[bold yellow]🌐 Please select your language / Lütfen dilinizi seçin[/bold yellow]\n\n"
        "  [bold cyan]1.[/bold cyan] 🇬🇧 English\n"
        "  [bold cyan]2.[/bold cyan] 🇹🇷 Türkçe",
        title="[bold cyan]Language / Dil[/bold cyan]",
        border_style="cyan",
        padding=(1, 2)
    ))
    
    lang_choice = Prompt.ask("[bold yellow]Your choice / Seçiminiz[/bold yellow]", choices=["1", "2"], default="1")
    current_lang = "en" if lang_choice == "1" else "tr"
    language = current_lang
    
    clear_screen()
    print_banner()
    
    console.print(Panel(
        f"[bold yellow]{t('welcome')}[/bold yellow]\n\n"
        f"[dim]{t('wizard_subtitle')}[/dim]",
        title=f"[bold cyan]{t('wizard_title')}[/bold cyan]",
        border_style="cyan",
        padding=(1, 2)
    ))
    
    console.print()
    
    # STEP 2: API Key
    console.print("[bold cyan]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/bold cyan]")
    console.print(f"[bold white]📌 {t('step')} 1/5:[/bold white] [yellow]{t('api_key_title')}[/yellow]")
    console.print(f"[dim]{t('api_key_desc')}[/dim]")
    
    load_dotenv(ENV_FILE)
    existing_key = os.getenv("GROQ_API_KEY", "")
    if existing_key and existing_key != "your_api_key_here":
        console.print(f"[green]{t('existing_key_found')}: {existing_key[:10]}...{existing_key[-4:]}[/green]")
        use_existing = Confirm.ask(f"[cyan]{t('use_existing')}[/cyan]", default=True)
        if use_existing:
            api_key = existing_key
        else:
            api_key = Prompt.ask(f"[bold yellow]{t('new_api_key')}[/bold yellow]")
    else:
        api_key = Prompt.ask(f"[bold yellow]{t('api_key')}[/bold yellow]")
    
    console.print()
    
    # STEP 3: Model Selection
    console.print("[bold cyan]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/bold cyan]")
    console.print(f"[bold white]📌 {t('step')} 2/5:[/bold white] [yellow]{t('model_title')}[/yellow]")
    console.print(f"[dim]{t('model_desc')}[/dim]\n")
    console.print(f"  [bold cyan]1.[/bold cyan] llama-3.3-70b-versatile [green]({t('recommended')})[/green]")
    console.print(f"  [bold cyan]2.[/bold cyan] llama-3.1-8b-instant [yellow]({t('fast')})[/yellow]")
    console.print("  [bold cyan]3.[/bold cyan] mixtral-8x7b-32768")
    console.print("  [bold cyan]4.[/bold cyan] gemma2-9b-it")
    
    model_choices = {
        "1": "llama-3.3-70b-versatile",
        "2": "llama-3.1-8b-instant",
        "3": "mixtral-8x7b-32768",
        "4": "gemma2-9b-it"
    }
    model_choice = Prompt.ask(f"[bold yellow]{t('your_choice')}[/bold yellow]", choices=["1", "2", "3", "4"], default="1")
    model = model_choices[model_choice]
    
    console.print()
    
    # STEP 4: Debounce Time
    console.print("[bold cyan]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/bold cyan]")
    console.print(f"[bold white]📌 {t('step')} 3/5:[/bold white] [yellow]{t('debounce_title')}[/yellow]")
    console.print(f"[dim]{t('debounce_desc')}[/dim]")
    
    debounce = IntPrompt.ask(f"[bold yellow]{t('debounce_prompt')}[/bold yellow]", default=10)
    
    console.print()
    
    # STEP 5: Branch Protection
    console.print("[bold cyan]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/bold cyan]")
    console.print(f"[bold white]📌 {t('step')} 4/5:[/bold white] [yellow]{t('branch_title')}[/yellow]")
    console.print(f"[dim]{t('branch_desc')}[/dim]")
    
    enable_protection = Confirm.ask(f"[cyan]{t('enable_protection')}[/cyan]", default=True)
    
    protected_branches = []
    if enable_protection:
        branches_input = Prompt.ask(
            f"[bold yellow]{t('protected_branches')}[/bold yellow]",
            default="main,master"
        )
        protected_branches = [b.strip() for b in branches_input.split(",") if b.strip()]
    
    console.print()
    
    # STEP 6: Commit Confirmation
    console.print("[bold cyan]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/bold cyan]")
    console.print(f"[bold white]📌 {t('step')} 5/5:[/bold white] [yellow]{t('confirm_title')}[/yellow]")
    console.print(f"[dim]{t('confirm_desc')}[/dim]")
    
    require_confirmation = Confirm.ask(f"[cyan]{t('require_confirm')}[/cyan]", default=False)
    
    # Create configuration
    config = {
        "api_key": api_key,
        "language": language,
        "model": model,
        "debounce_seconds": debounce,
        "protected_branches": protected_branches,
        "require_confirmation": require_confirmation,
        "dry_run": False,
        "custom_ignore": [],
    }
    
    # Save to .env
    save_config(config)
    
    console.print()
    console.print("[bold cyan]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/bold cyan]")
    
    # Show summary
    lang_display = "🇬🇧 English" if language == "en" else "🇹🇷 Türkçe"
    console.print(Panel(
        f"[bold green]{t('setup_complete')}[/bold green]\n\n"
        f"[bold white]{t('config_summary')}[/bold white]\n"
        f"  [cyan]•[/cyan] {t('lang')}: {lang_display}\n"
        f"  [cyan]•[/cyan] {t('model')}: {model}\n"
        f"  [cyan]•[/cyan] {t('wait')}: {debounce} {t('seconds')}\n"
        f"  [cyan]•[/cyan] {t('protected')}: {', '.join(protected_branches) if protected_branches else t('none')}\n"
        f"  [cyan]•[/cyan] {t('confirm_required')}: {t('yes') if require_confirmation else t('no')}\n\n"
        f"[dim]{t('change_settings')}\n{t('or_run')} python commiter.py --setup[/dim]",
        title=f"[bold cyan]{t('setup_success')}[/bold cyan]",
        border_style="green",
        padding=(1, 2)
    ))
    
    console.print()
    if Confirm.ask(f"[bold cyan]{t('start_now')}[/bold cyan]", default=True):
        return config
    else:
        console.print(f"[dim]{t('restart_hint')} python commiter.py[/dim]")
        sys.exit(0)


def show_settings_menu(config):
    """Show settings menu."""
    global current_lang
    
    while True:
        clear_screen()
        print_banner()
        
        console.print(Panel(
            f"[bold white]{t('settings_desc').split(chr(10))[0]}[/bold white]\n"
            f"[dim]{t('settings_desc').split(chr(10))[1] if chr(10) in t('settings_desc') else ''}[/dim]",
            title=f"[bold cyan]{t('settings_menu')}[/bold cyan]",
            border_style="cyan"
        ))
        
        lang_display = "Türkçe" if config['language'] == 'tr' else "English"
        on_off = lambda x: t('on') if x else t('off')
        
        console.print()
        console.print(f"  [bold cyan]1.[/bold cyan] {t('change_lang')} [dim]({t('current')}: {lang_display})[/dim]")
        console.print(f"  [bold cyan]2.[/bold cyan] {t('change_model')} [dim]({t('current')}: {config['model']})[/dim]")
        console.print(f"  [bold cyan]3.[/bold cyan] {t('change_debounce')} [dim]({t('current')}: {config['debounce_seconds']}s)[/dim]")
        console.print(f"  [bold cyan]4.[/bold cyan] {t('change_protection')} [dim]({t('current')}: {', '.join(config['protected_branches']) if config['protected_branches'] else t('off')})[/dim]")
        console.print(f"  [bold cyan]5.[/bold cyan] {t('change_confirm')} [dim]({t('current')}: {on_off(config['require_confirmation'])})[/dim]")
        console.print(f"  [bold cyan]6.[/bold cyan] {t('change_dryrun')} [dim]({t('current')}: {on_off(config.get('dry_run', False))})[/dim]")
        console.print(f"  [bold cyan]7.[/bold cyan] {t('show_stats')}")
        console.print(f"  [bold cyan]8.[/bold cyan] {t('redo_setup')}")
        console.print(f"  [bold cyan]0.[/bold cyan] {t('go_back')}")
        console.print()
        
        choice = Prompt.ask(f"[bold yellow]{t('your_choice')}[/bold yellow]", choices=["0", "1", "2", "3", "4", "5", "6", "7", "8"], default="0")
        
        if choice == "0":
            return config
        elif choice == "1":
            config["language"] = "en" if config["language"] == "tr" else "tr"
            current_lang = config["language"]
            save_config(config)
            console.print(f"[green]{t('lang_changed')} {'English' if config['language'] == 'en' else 'Türkçe'}[/green]")
        elif choice == "2":
            console.print("\n  [bold cyan]1.[/bold cyan] llama-3.3-70b-versatile")
            console.print("  [bold cyan]2.[/bold cyan] llama-3.1-8b-instant")
            console.print("  [bold cyan]3.[/bold cyan] mixtral-8x7b-32768")
            console.print("  [bold cyan]4.[/bold cyan] gemma2-9b-it")
            m = Prompt.ask(t('model'), choices=["1", "2", "3", "4"])
            models = {"1": "llama-3.3-70b-versatile", "2": "llama-3.1-8b-instant", "3": "mixtral-8x7b-32768", "4": "gemma2-9b-it"}
            config["model"] = models[m]
            save_config(config)
        elif choice == "3":
            config["debounce_seconds"] = IntPrompt.ask(t('new_debounce'), default=config["debounce_seconds"])
            save_config(config)
        elif choice == "4":
            branches = Prompt.ask(t('branches_prompt'), default=",".join(config["protected_branches"]))
            config["protected_branches"] = [b.strip() for b in branches.split(",") if b.strip()]
            save_config(config)
        elif choice == "5":
            config["require_confirmation"] = not config["require_confirmation"]
            save_config(config)
            console.print(f"[green]{t('confirm_changed')} {t('on') if config['require_confirmation'] else t('off')}[/green]")
        elif choice == "6":
            config["dry_run"] = not config.get("dry_run", False)
            save_config(config)
            console.print(f"[green]{t('dryrun_changed')} {t('on') if config['dry_run'] else t('off')}[/green]")
        elif choice == "7":
            console.print()
            show_stats()
            Prompt.ask(f"\n[dim]{t('press_enter')}[/dim]")
        elif choice == "8":
            if Confirm.ask(f"[bold red]{t('confirm_redo')}[/bold red]", default=False):
                return run_setup_wizard()
        
        time.sleep(0.5)


def print_config_table(config):
    """Show active configuration."""
    table = Table(title=t("active_config"), border_style="blue", show_header=False)
    table.add_column("Setting" if current_lang == "en" else "Ayar", style="bold cyan", width=20)
    table.add_column("Value" if current_lang == "en" else "Değer", style="bold white")
    
    table.add_row(f"🤖 {t('model')}", config["model"])
    table.add_row(f"🌐 {t('lang')}", "🇬🇧 English" if config["language"] == "en" else "🇹🇷 Türkçe")
    table.add_row(f"⏱️ {t('wait')}", f"{config['debounce_seconds']} {t('seconds')}")
    table.add_row("🔍 Dry-Run", t("active") if config.get("dry_run", False) else t("inactive"))
    table.add_row(f"✅ {t('confirm_title')}", t("required") if config["require_confirmation"] else t("inactive"))
    table.add_row(f"🔒 {t('protected')}", ", ".join(config["protected_branches"]) if config["protected_branches"] else t("none"))
    
    console.print(table)


class GitAutoCommitter(FileSystemEventHandler):
    def __init__(self, config):
        self.config = config
        self.client = Groq(api_key=config["api_key"])
    
    def on_modified(self, event):
        global last_commit_time
        
        if should_ignore(event.src_path, self.config) or event.is_directory:
            return

        if time.time() - last_commit_time < self.config["debounce_seconds"]:
            return

        console.print(f"\n[bold yellow]{t('change_detected')}[/bold yellow] [cyan]{os.path.basename(event.src_path)}[/cyan] [{get_time()}]")
        self.process_git_commit()

    def process_git_commit(self):
        global last_commit_time
        
        # Branch protection check
        if is_protected_branch(self.config):
            console.print(Panel(
                f"[bold red]{t('protected_branch_warning')}[/bold red]\n"
                f"Branch '[yellow]{get_current_branch()}[/yellow]' {t('protected_branch_msg')}",
                title="🔒 Branch Protection",
                border_style="red"
            ))
            return
        
        # 1. Stage
        subprocess.run(["git", "add", "."], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        # 2. Get Diff
        diff_process = subprocess.run(["git", "diff", "--cached"], capture_output=True, text=True)
        diff_content = diff_process.stdout

        if not diff_content.strip():
            return 

        # 3. AI Commit Message
        with console.status(f"[bold green]{t('ai_writing')}", spinner="dots12"):
            try:
                chat_completion = self.client.chat.completions.create(
                    messages=[
                        {
                            "role": "system",
                            "content": get_commit_prompt(self.config["language"])
                        },
                        {
                            "role": "user",
                            "content": diff_content,
                        }
                    ],
                    model=self.config["model"],
                    temperature=0.3, 
                )
                commit_msg = chat_completion.choices[0].message.content.strip().replace('"', '').replace("'", "")

                # Dry-run mode
                if self.config.get("dry_run", False):
                    console.print(Panel(
                        f"[bold cyan]{t('dry_run_mode')}[/bold cyan]\n\n"
                        f"[bold white]{t('commit_msg')}:[/bold white] {commit_msg}\n\n"
                        f"[dim]{t('no_real_commit')}[/dim]",
                        title=t("preview"),
                        border_style="cyan"
                    ))
                    subprocess.run(["git", "reset", "HEAD"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    return

                # Confirmation
                if self.config["require_confirmation"]:
                    console.print(f"\n[bold yellow]{t('suggested_msg')}[/bold yellow]\n   {commit_msg}\n")
                    if not Confirm.ask(f"[bold cyan]{t('confirm_commit')}[/bold cyan]"):
                        subprocess.run(["git", "reset", "HEAD"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                        console.print(f"[dim]{t('commit_cancelled')}[/dim]")
                        return

                # 4. Commit
                subprocess.run(["git", "commit", "-m", commit_msg], stdout=subprocess.DEVNULL)
                
                # 5. Push
                with console.status(f"[bold blue]{t('pushing')}", spinner="earth"):
                    push_res = subprocess.run(["git", "push"], capture_output=True, text=True)
                    
                    if push_res.returncode == 0:
                        push_status = f"[bold green]{t('push_success')}[/bold green]"
                        push_log = f"[dim]{t('github_updated')}[/dim]"
                    else:
                        push_status = f"[bold red]{t('push_failed')}[/bold red]"
                        push_log = f"[red]{push_res.stderr.strip()}[/red]"

                # 6. Update stats
                stats = update_stats()

                # 7. Success panel
                console.print(Panel(
                    f"[bold white]{t('message')}:[/bold white] {commit_msg}\n\n"
                    f"[bold white]{t('push')}:[/bold white] {push_status}\n{push_log}\n\n"
                    f"[dim]📊 {t('today')}: {stats['daily'].get(get_date(), 0)} {t('commit')} | {t('total_commits')}: {stats['total']} {t('commit')}[/dim]",
                    title=f"[bold green]{t('commit_success')} ({get_time()})[/bold green]",
                    border_style="green",
                    expand=False
                ))
                
                last_commit_time = time.time()
                
            except Exception as e:
                console.print(f"[bold red]{t('error')}[/bold red] {e}")


def main():
    """Main function."""
    global current_lang
    
    # Check command line arguments
    if "--setup" in sys.argv or "-s" in sys.argv:
        config = run_setup_wizard()
    elif "--settings" in sys.argv:
        if is_first_run():
            config = run_setup_wizard()
        else:
            config = load_config()
            config = show_settings_menu(config)
    elif is_first_run():
        # First run
        config = run_setup_wizard()
    else:
        config = load_config()
    
    # API key check
    if not config.get("api_key"):
        console.print(Panel(
            f"[bold red]{t('api_key_missing')}[/bold red]\n"
            f"[dim]{t('complete_setup')} python commiter.py --setup[/dim]",
            title=t("error"),
            border_style="red"
        ))
        sys.exit(1)
    
    # Main screen
    clear_screen()
    print_banner()
    
    console.print(Panel(
        f"[bold white]{t('watching_dir')}:[/bold white] {os.getcwd()}\n"
        f"[bold white]{t('active_branch')}:[/bold white] {get_current_branch()}",
        title=f"[bold cyan]{t('workspace')}[/bold cyan]",
        border_style="blue"
    ))
    
    console.print()
    print_config_table(config)
    console.print()
    show_stats()
    
    console.print()
    console.print(f"[dim]{t('tip')} {t('change_settings_cmd')} [bold]python commiter.py --settings[/bold][/dim]")
    console.print(f"[dim]{t('tip')} {t('or_edit_env')}[/dim]")
    console.print()
    console.print(f"[bold green]{t('waiting')}[/bold green] [dim]({t('stop_hint')})[/dim]\n")
    
    # Start observer
    event_handler = GitAutoCommitter(config)
    observer = Observer()
    observer.schedule(event_handler, ".", recursive=True)
    observer.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        console.print("\n")
        console.print(Panel(
            f"[bold red]{t('stopped')}[/bold red]",
            border_style="red"
        ))
        show_stats()
    observer.join()


if __name__ == "__main__":
    main()