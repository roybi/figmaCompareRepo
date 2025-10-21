#!/usr/bin/env python3
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import asyncio
import threading
from client.mcp_client import MCPClient

class FigmaComparisonGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Figma Comparison Tool")
        self.root.geometry("600x550")
        
        # Style
        style = ttk.Style()
        style.configure('TButton', padding=6)
        style.configure('TLabel', padding=6)
        
        # Create main frame
        main_frame = ttk.Frame(root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title = ttk.Label(main_frame, text="Figma Comparison Tool", font=('Arial', 16, 'bold'))
        title.grid(row=0, column=0, columnspan=2, pady=10)
        
        # Figma URL
        ttk.Label(main_frame, text="Figma Link:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.figma_entry = ttk.Entry(main_frame, width=50)
        self.figma_entry.grid(row=1, column=1, pady=5, padx=5)
        
        help_text = ttk.Label(main_frame, text="Right-click frame in Figma → Copy link to selection", 
                             font=('Arial', 8), foreground='gray')
        help_text.grid(row=2, column=1, sticky=tk.W, padx=5)
        
        # Web URL
        ttk.Label(main_frame, text="Live URL:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.url_entry = ttk.Entry(main_frame, width=50)
        self.url_entry.grid(row=3, column=1, pady=5, padx=5)
        
        # Authentication section
        auth_separator = ttk.Separator(main_frame, orient='horizontal')
        auth_separator.grid(row=4, column=0, columnspan=2, sticky='ew', pady=15)
        
        auth_title = ttk.Label(main_frame, text="Web Authentication (Optional)", font=('Arial', 12, 'bold'))
        auth_title.grid(row=5, column=0, columnspan=2, pady=5)
        
        # Username
        ttk.Label(main_frame, text="Username:").grid(row=6, column=0, sticky=tk.W, pady=2)
        self.username_entry = ttk.Entry(main_frame, width=50)
        self.username_entry.grid(row=6, column=1, pady=2, padx=5)
        
        # Password
        ttk.Label(main_frame, text="Password:").grid(row=7, column=0, sticky=tk.W, pady=2)
        self.password_entry = ttk.Entry(main_frame, width=50, show="*")
        self.password_entry.grid(row=7, column=1, pady=2, padx=5)
        
        auth_help = ttk.Label(main_frame, text="Leave blank if the website doesn't require login", 
                             font=('Arial', 8), foreground='gray')
        auth_help.grid(row=8, column=1, sticky=tk.W, padx=5)
        
        # Output filename (optional)
        ttk.Label(main_frame, text="Output File:").grid(row=9, column=0, sticky=tk.W, pady=5)
        output_frame = ttk.Frame(main_frame)
        output_frame.grid(row=9, column=1, pady=5, sticky=tk.W)
        
        self.output_entry = ttk.Entry(output_frame, width=35)
        self.output_entry.grid(row=0, column=0, padx=(0, 5))
        
        browse_btn = ttk.Button(output_frame, text="Browse...", command=self.browse_output)
        browse_btn.grid(row=0, column=1)
        
        optional_label = ttk.Label(main_frame, text="(Optional - leave blank for auto-generated)", 
                                  font=('Arial', 8), foreground='gray')
        optional_label.grid(row=10, column=1, sticky=tk.W, padx=5)
        
        # Compare button
        self.compare_btn = ttk.Button(main_frame, text="Compare", command=self.start_comparison)
        self.compare_btn.grid(row=11, column=0, columnspan=2, pady=20)
        
        # Progress
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate', length=400)
        self.progress.grid(row=12, column=0, columnspan=2, pady=10)
        
        # Status
        self.status_label = ttk.Label(main_frame, text="Ready", font=('Arial', 9))
        self.status_label.grid(row=13, column=0, columnspan=2)
        
        # Result text
        self.result_text = tk.Text(main_frame, height=8, width=70, state='disabled')
        self.result_text.grid(row=14, column=0, columnspan=2, pady=10)
        
    def browse_output(self):
        """Browse for output file"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")]
        )
        if filename:
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, filename)
    
    def start_comparison(self):
        """Start comparison in background thread"""
        figma_url = self.figma_entry.get().strip()
        web_url = self.url_entry.get().strip()
        
        if not figma_url:
            messagebox.showerror("Error", "Please enter a Figma link")
            return
        
        if not web_url:
            messagebox.showerror("Error", "Please enter a live URL")
            return
        
        output_file = self.output_entry.get().strip() or None
        
        # Disable button and start progress
        self.compare_btn.config(state='disabled')
        self.progress.start()
        self.status_label.config(text="Comparing...")
        
        # Run in thread
        thread = threading.Thread(
            target=self.run_comparison_thread,
            args=(figma_url, web_url, output_file)
        )
        thread.start()
    
    def run_comparison_thread(self, figma_url, web_url, output_file):
        """Run comparison in separate thread"""
        try:
            result = asyncio.run(self.run_comparison(figma_url, web_url, output_file))
            self.root.after(0, self.on_comparison_complete, result)
        except Exception as e:
            self.root.after(0, self.on_comparison_error, str(e))
    
    async def run_comparison(self, figma_url, web_url, output_file):
        """Run the actual comparison"""
        async with MCPClient("server/mcp_server.py") as client:
            arguments = {
                "figma_url": figma_url,
                "web_url": web_url
            }
            
            if output_file:
                arguments["output_filename"] = output_file
            
            # Add authentication credentials if provided
            username = self.username_entry.get().strip()
            password = self.password_entry.get().strip()
            
            if username and password:
                arguments["web_username"] = username
                arguments["web_password"] = password
            
            result = await client.call_tool("compare_figma_to_url", arguments)
            return result
    
    def on_comparison_complete(self, result):
        """Handle completion"""
        self.progress.stop()
        self.compare_btn.config(state='normal')
        self.status_label.config(text="Comparison complete!")
        
        # Display result
        self.result_text.config(state='normal')
        self.result_text.delete(1.0, tk.END)
        
        if result and "content" in result:
            for content in result["content"]:
                if content.get("type") == "text":
                    self.result_text.insert(tk.END, content["text"])
        
        self.result_text.config(state='disabled')
        
        messagebox.showinfo("Success", "Comparison complete! Check the outputs folder.")
    
    def on_comparison_error(self, error):
        """Handle error"""
        self.progress.stop()
        self.compare_btn.config(state='normal')
        self.status_label.config(text="Error occurred")
        
        messagebox.showerror("Error", f"Comparison failed:\n{error}")

def main():
    root = tk.Tk()
    app = FigmaComparisonGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()