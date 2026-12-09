"""
GENESIS AI — first API-powered desktop assistant.
Python 3.8+; standard library only (Tkinter + urllib).
The API key is kept in memory for this session and is never written to disk.
"""
import json
import threading
import urllib.request
import urllib.error
import tkinter as tk
from tkinter import ttk, messagebox

DEFAULT_BASE_URL = "https://api.openai.com/v1"
DEFAULT_MODEL = "gpt-4.1-mini"

SYSTEM_PROMPT = (
    "You are GENESIS AI, a helpful, honest, curious AI assistant. "
    "Explain clearly, admit uncertainty, and prioritize safety."
)

class GenesisAI:
    def __init__(self, root):
        self.root = root
        self.root.title("GENESIS AI")
        self.root.geometry("820x650")
        self.root.minsize(620, 480)
        self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        self.busy = False

        self._build_ui()
        self._append("GENESIS AI", "Welcome! Enter your API settings above, then send a message.\n"
                      "Your API key is used only in memory during this session.")

    def _build_ui(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        top = ttk.Frame(self.root, padding=10)
        top.pack(fill="x")

        ttk.Label(top, text="API key").grid(row=0, column=0, sticky="w")
        self.key_var = tk.StringVar()
        self.key_entry = ttk.Entry(top, textvariable=self.key_var, show="•", width=42)
        self.key_entry.grid(row=0, column=1, sticky="ew", padx=6)

        ttk.Label(top, text="Model").grid(row=1, column=0, sticky="w", pady=(8, 0))
        self.model_var = tk.StringVar(value=DEFAULT_MODEL)
        ttk.Entry(top, textvariable=self.model_var).grid(row=1, column=1, sticky="ew", padx=6, pady=(8, 0))

        ttk.Label(top, text="API base URL").grid(row=2, column=0, sticky="w", pady=(8, 0))
        self.url_var = tk.StringVar(value=DEFAULT_BASE_URL)
        ttk.Entry(top, textvariable=self.url_var).grid(row=2, column=1, sticky="ew", padx=6, pady=(8, 0))
        top.columnconfigure(1, weight=1)

        self.chat = tk.Text(self.root, wrap="word", state="disabled", padx=12, pady=12,
                            font=("Segoe UI", 10))
        self.chat.pack(fill="both", expand=True, padx=10, pady=(0, 8))
        self.chat.tag_configure("speaker", font=("Segoe UI", 10, "bold"))
        self.chat.tag_configure("user", foreground="#1459a6")
        self.chat.tag_configure("assistant", foreground="#176b3a")
        self.chat.tag_configure("error", foreground="#b3261e")

        bottom = ttk.Frame(self.root, padding=(10, 0, 10, 10))
        bottom.pack(fill="x")
        self.input = tk.Text(bottom, height=4, wrap="word", font=("Segoe UI", 10))
        self.input.pack(side="left", fill="both", expand=True)
        self.input.bind("<Control-Return>", self._send_shortcut)
        self.send_button = ttk.Button(bottom, text="Send", command=self.send)
        self.send_button.pack(side="left", padx=(8, 0), fill="y")

        footer = ttk.Frame(self.root, padding=(10, 0, 10, 8))
        footer.pack(fill="x")
        ttk.Button(footer, text="New chat", command=self.new_chat).pack(side="left")
        ttk.Label(footer, text="Ctrl+Enter to send  •  API usage may cost money",
                  foreground="#666").pack(side="right")

    def _append(self, speaker, text, tag=None):
        self.chat.configure(state="normal")
        self.chat.insert("end", speaker + "\n", ("speaker",))
        self.chat.insert("end", text + "\n\n", (tag,) if tag else ())
        self.chat.see("end")
        self.chat.configure(state="disabled")

    def _send_shortcut(self, event):
        self.send()
        return "break"

    def send(self):
        if self.busy:
            return
        text = self.input.get("1.0", "end").strip()
        if not text:
            return
        api_key = self.key_var.get().strip()
        base_url = self.url_var.get().strip().rstrip("/")
        model = self.model_var.get().strip()
        if not api_key:
            messagebox.showwarning("API key needed",
                "A parent/guardian should set up and manage the API account and key. "
                "Paste the authorised key here; it will not be saved.")
            return
        if not base_url.startswith("https://"):
            messagebox.showerror("Invalid URL", "Use a secure HTTPS API base URL.")
            return
        if not model:
            messagebox.showerror("Model needed", "Enter the model name provided by your API provider.")
            return

        self.input.delete("1.0", "end")
        self.messages.append({"role": "user", "content": text})
        self._append("You", text, "user")
        self.busy = True
        self.send_button.configure(state="disabled", text="Thinking…")
        threading.Thread(target=self._request, args=(api_key, base_url, model), daemon=True).start()

    def _request(self, api_key, base_url, model):
        payload = {
            "model": model,
            "messages": self.messages,
            "temperature": 0.7
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            base_url + "/chat/completions",
            data=data,
            headers={
                "Content-Type": "application/json",
                "Authorization": "Bearer " + api_key
            },
            method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=90) as response:
                result = json.loads(response.read().decode("utf-8"))
            answer = result["choices"][0]["message"]["content"]
            if isinstance(answer, list):
                answer = "\n".join(
                    part.get("text", "") for part in answer if isinstance(part, dict)
                )
            self.messages.append({"role": "assistant", "content": answer})
            self.root.after(0, self._finish, answer, None)
        except urllib.error.HTTPError as e:
            try:
                detail = e.read().decode("utf-8")[:1200]
            except Exception:
                detail = str(e)
            self.root.after(0, self._finish, None,
                            "API error " + str(e.code) + ": " + detail)
        except Exception as e:
            self.root.after(0, self._finish, None, str(e))

    def _finish(self, answer, error):
        if error:
            self._append("GENESIS AI — Error", error, "error")
            # Remove the unanswered user turn so retrying does not duplicate context.
            if self.messages and self.messages[-1]["role"] == "user":
                self.messages.pop()
        else:
            self._append("GENESIS AI", answer, "assistant")
        self.busy = False
        self.send_button.configure(state="normal", text="Send")

    def new_chat(self):
        if self.busy:
            return
        self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        self.chat.configure(state="normal")
        self.chat.delete("1.0", "end")
        self.chat.configure(state="disabled")
        self._append("GENESIS AI", "New conversation started.")

if __name__ == "__main__":
    root = tk.Tk()
    app = GenesisAI(root)
    root.mainloop()
