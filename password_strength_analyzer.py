import tkinter as tk
from tkinter import ttk
import re
import string
import math
import secrets

class PasswordStrengthAnalyzer:
    def __init__(self, root):
        self.root = root
        self.root.title("Password Strength Analyzer")
        self.root.geometry("700x800")
        self.root.resizable(True, True)
        
        # Common weak passwords list (subset)
        self.common_passwords = {
            'password', '123456', 'password123', 'admin', 'qwerty', 'letmein',
            'welcome', 'monkey', '1234567890', 'abc123', 'password1', '12345678',
            'qwerty123', 'password12', '123456789', 'welcome123', 'admin123',
            'password321', 'master', 'hello', 'login', 'passw0rd', 'p@ssword',
            'p@ssw0rd', 'pass123', 'test123', 'user123', 'guest', 'root'
        }
        
        self.setup_gui()
        self.setup_styles()
    
    def setup_styles(self):
        """Configure custom styles"""
        style = ttk.Style()
        
        # Title style
        style.configure("Title.TLabel", font=("Arial", 16, "bold"))
        
        # Strength indicator styles
        style.configure("Weak.TLabel", background="#ff4444", foreground="white", 
                       font=("Arial", 12, "bold"))
        style.configure("Fair.TLabel", background="#ff8800", foreground="white", 
                       font=("Arial", 12, "bold"))
        style.configure("Good.TLabel", background="#4488ff", foreground="white", 
                       font=("Arial", 12, "bold"))
        style.configure("Strong.TLabel", background="#44aa44", foreground="white", 
                       font=("Arial", 12, "bold"))
        style.configure("VeryStrong.TLabel", background="#006600", foreground="white", 
                       font=("Arial", 12, "bold"))
        
        # Criteria styles
        style.configure("Pass.TLabel", foreground="#006600", font=("Arial", 10, "bold"))
        style.configure("Fail.TLabel", foreground="#cc0000", font=("Arial", 10))
        style.configure("Warning.TLabel", foreground="#ff6600", font=("Arial", 10, "bold"))
    
    def setup_gui(self):
        """Create the GUI elements"""
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Password Strength Analyzer", 
                               style="Title.TLabel")
        title_label.grid(row=0, column=0, pady=(0, 20))
        
        # Password input section
        input_frame = ttk.LabelFrame(main_frame, text="Password Input", padding="15")
        input_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        input_frame.columnconfigure(0, weight=1)
        
        # Password entry with show/hide toggle
        password_container = ttk.Frame(input_frame)
        password_container.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        password_container.columnconfigure(0, weight=1)
        
        self.password_var = tk.StringVar()
        self.password_var.trace('w', self.on_password_change)
        
        self.password_entry = ttk.Entry(password_container, textvariable=self.password_var, 
                                       font=("Arial", 12), show="*", width=40)
        self.password_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        
        self.show_password_var = tk.BooleanVar()
        show_check = ttk.Checkbutton(password_container, text="Show Password", 
                                    variable=self.show_password_var,
                                    command=self.toggle_password_visibility)
        show_check.grid(row=0, column=1)
        
        # Generate password button
        ttk.Button(input_frame, text="Generate Strong Password", 
                  command=self.generate_password).grid(row=1, column=0, pady=(5, 0))
        
        # Strength indicator
        strength_frame = ttk.LabelFrame(main_frame, text="Password Strength", padding="15")
        strength_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        strength_frame.columnconfigure(0, weight=1)
        
        # Strength bar
        self.strength_progress = ttk.Progressbar(strength_frame, length=400, 
                                               mode='determinate')
        self.strength_progress.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Strength label
        self.strength_label = ttk.Label(strength_frame, text="Enter a password to analyze", 
                                       anchor=tk.CENTER)
        self.strength_label.grid(row=1, column=0, pady=(0, 10))
        
        # Score display
        self.score_label = ttk.Label(strength_frame, text="Score: 0/100", 
                                    font=("Arial", 10, "bold"))
        self.score_label.grid(row=2, column=0)
        
        # Criteria checklist
        criteria_frame = ttk.LabelFrame(main_frame, text="Password Criteria", padding="15")
        criteria_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        
        self.criteria_labels = {}
        criteria = [
            ("length", "At least 8 characters long"),
            ("lowercase", "Contains lowercase letters (a-z)"),
            ("uppercase", "Contains uppercase letters (A-Z)"),
            ("numbers", "Contains numbers (0-9)"),
            ("special", "Contains special characters (!@#$%^&*)"),
            ("no_common", "Not a common/weak password"),
            ("no_patterns", "No obvious patterns or sequences"),
            ("entropy", "High entropy (randomness)")
        ]
        
        for i, (key, text) in enumerate(criteria):
            self.criteria_labels[key] = ttk.Label(criteria_frame, text=f"✗ {text}")
            self.criteria_labels[key].grid(row=i, column=0, sticky=tk.W, pady=2)
        
        # Detailed analysis
        analysis_frame = ttk.LabelFrame(main_frame, text="Detailed Analysis", padding="15")
        analysis_frame.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        analysis_frame.columnconfigure(0, weight=1)
        
        self.analysis_text = tk.Text(analysis_frame, height=6, width=60, wrap=tk.WORD,
                                   font=("Arial", 10), state=tk.DISABLED)
        self.analysis_text.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        # Scrollbar for analysis text
        scrollbar = ttk.Scrollbar(analysis_frame, orient=tk.VERTICAL, 
                                 command=self.analysis_text.yview)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.analysis_text.configure(yscrollcommand=scrollbar.set)
        
        # Recommendations
        recommendations_frame = ttk.LabelFrame(main_frame, text="Recommendations", padding="15")
        recommendations_frame.grid(row=5, column=0, sticky=(tk.W, tk.E))
        recommendations_frame.columnconfigure(0, weight=1)
        
        self.recommendations_text = tk.Text(recommendations_frame, height=4, width=60, 
                                          wrap=tk.WORD, font=("Arial", 10), 
                                          state=tk.DISABLED)
        self.recommendations_text.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        # Configure row weights
        for i in range(6):
            main_frame.rowconfigure(i, weight=0)
        main_frame.rowconfigure(4, weight=1)  # Analysis frame gets extra space
    
    def toggle_password_visibility(self):
        """Toggle password visibility"""
        if self.show_password_var.get():
            self.password_entry.config(show="")
        else:
            self.password_entry.config(show="*")
    
    def on_password_change(self, *args):
        """Called when password changes"""
        password = self.password_var.get()
        self.analyze_password(password)
    
    def analyze_password(self, password):
        """Analyze password strength"""
        if not password:
            self.reset_display()
            return
        
        # Calculate individual criteria scores
        criteria_results = self.check_criteria(password)
        
        # Calculate overall score
        total_score = self.calculate_score(password, criteria_results)
        
        # Update UI
        self.update_strength_display(total_score)
        self.update_criteria_display(criteria_results)
        self.update_analysis_display(password, criteria_results, total_score)
        self.update_recommendations(password, criteria_results, total_score)
    
    def check_criteria(self, password):
        """Check individual password criteria"""
        results = {}
        
        # Length check
        results['length'] = len(password) >= 8
        results['length_score'] = min(len(password) * 2, 20)  # Max 20 points
        
        # Character type checks
        results['lowercase'] = bool(re.search(r'[a-z]', password))
        results['uppercase'] = bool(re.search(r'[A-Z]', password))
        results['numbers'] = bool(re.search(r'[0-9]', password))
        results['special'] = bool(re.search(r'[!@#$%^&*()_+\-=\[\]{};\':"\\|,.<>\/?]', password))
        
        # Common password check
        results['no_common'] = password.lower() not in self.common_passwords
        
        # Pattern checks
        results['no_patterns'] = self.check_patterns(password)
        
        # Entropy calculation
        results['entropy'] = self.calculate_entropy(password)
        results['entropy_score'] = min(results['entropy'] * 2, 25)  # Max 25 points
        
        return results
    
    def check_patterns(self, password):
        """Check for common patterns"""
        # Sequential numbers
        if re.search(r'(012|123|234|345|456|567|678|789)', password):
            return False
        
        # Sequential letters
        if re.search(r'(abc|bcd|cde|def|efg|fgh|ghi|hij|ijk|jkl|klm|lmn|mno|nop|opq|pqr|qrs|rst|stu|tuv|uvw|vwx|wxy|xyz)', password.lower()):
            return False
        
        # Repeated characters
        if re.search(r'(.)\1{2,}', password):
            return False
        
        # Keyboard patterns
        keyboard_patterns = ['qwerty', 'asdf', 'zxcv', '1234', 'qwer', 'asdfgh']
        for pattern in keyboard_patterns:
            if pattern in password.lower():
                return False
        
        return True
    
    def calculate_entropy(self, password):
        """Calculate password entropy"""
        charset_size = 0
        
        if re.search(r'[a-z]', password):
            charset_size += 26
        if re.search(r'[A-Z]', password):
            charset_size += 26
        if re.search(r'[0-9]', password):
            charset_size += 10
        if re.search(r'[!@#$%^&*()_+\-=\[\]{};\':"\\|,.<>\/?]', password):
            charset_size += 32
        
        if charset_size == 0:
            return 0
        
        entropy = len(password) * math.log2(charset_size)
        return entropy
    
    def calculate_score(self, password, criteria):
        """Calculate overall password score"""
        score = 0
        
        # Length score (0-20 points)
        score += criteria['length_score']
        
        # Character diversity (0-20 points)
        char_types = sum([criteria['lowercase'], criteria['uppercase'], 
                         criteria['numbers'], criteria['special']])
        score += char_types * 5
        
        # No common passwords (0-15 points)
        if criteria['no_common']:
            score += 15
        
        # No patterns (0-10 points)
        if criteria['no_patterns']:
            score += 10
        
        # Entropy score (0-25 points)
        score += criteria['entropy_score']
        
        # Bonus for very long passwords
        if len(password) >= 16:
            score += 5
        if len(password) >= 20:
            score += 5
        
        return min(score, 100)
    
    def get_strength_category(self, score):
        """Get strength category based on score"""
        if score < 20:
            return "Very Weak", "Weak.TLabel", "#ff4444"
        elif score < 40:
            return "Weak", "Weak.TLabel", "#ff4444"
        elif score < 60:
            return "Fair", "Fair.TLabel", "#ff8800"
        elif score < 80:
            return "Good", "Good.TLabel", "#4488ff"
        elif score < 95:
            return "Strong", "Strong.TLabel", "#44aa44"
        else:
            return "Very Strong", "VeryStrong.TLabel", "#006600"
    
    def update_strength_display(self, score):
        """Update strength indicator"""
        self.strength_progress['value'] = score
        
        strength, style, color = self.get_strength_category(score)
        self.strength_label.config(text=strength, style=style)
        self.score_label.config(text=f"Score: {score}/100")
    
    def update_criteria_display(self, criteria):
        """Update criteria checklist"""
        checks = {
            'length': criteria['length'],
            'lowercase': criteria['lowercase'],
            'uppercase': criteria['uppercase'],
            'numbers': criteria['numbers'],
            'special': criteria['special'],
            'no_common': criteria['no_common'],
            'no_patterns': criteria['no_patterns'],
            'entropy': criteria['entropy'] >= 40  # Good entropy threshold
        }
        
        for key, passed in checks.items():
            if passed:
                symbol = "✓"
                style = "Pass.TLabel"
            else:
                symbol = "✗"
                style = "Fail.TLabel"
            
            current_text = self.criteria_labels[key]['text']
            new_text = f"{symbol} {current_text[2:]}"  # Replace first 2 chars
            self.criteria_labels[key].config(text=new_text, style=style)
    
    def update_analysis_display(self, password, criteria, score):
        """Update detailed analysis"""
        analysis = []
        
        analysis.append(f"Password Length: {len(password)} characters")
        analysis.append(f"Entropy: {criteria['entropy']:.1f} bits")
        
        char_types = []
        if criteria['lowercase']: char_types.append("lowercase")
        if criteria['uppercase']: char_types.append("uppercase")
        if criteria['numbers']: char_types.append("numbers")
        if criteria['special']: char_types.append("special characters")
        
        analysis.append(f"Character Types: {', '.join(char_types) if char_types else 'None'}")
        
        # Time to crack estimation
        crack_time = self.estimate_crack_time(criteria['entropy'])
        analysis.append(f"Estimated Time to Crack: {crack_time}")
        
        # Specific issues
        if not criteria['no_common']:
            analysis.append("⚠️ WARNING: This is a commonly used password!")
        
        if not criteria['no_patterns']:
            analysis.append("⚠️ WARNING: Contains predictable patterns!")
        
        if len(password) < 8:
            analysis.append("⚠️ WARNING: Password is too short!")
        
        self.analysis_text.config(state=tk.NORMAL)
        self.analysis_text.delete(1.0, tk.END)
        self.analysis_text.insert(tk.END, '\n'.join(analysis))
        self.analysis_text.config(state=tk.DISABLED)
    
    def estimate_crack_time(self, entropy):
        """Estimate time to crack password"""
        if entropy < 28:
            return "Instantly"
        elif entropy < 35:
            return "Seconds"
        elif entropy < 44:
            return "Minutes"
        elif entropy < 50:
            return "Hours"
        elif entropy < 60:
            return "Days"
        elif entropy < 70:
            return "Years"
        else:
            return "Centuries"
    
    def update_recommendations(self, password, criteria, score):
        """Update recommendations"""
        recommendations = []
        
        if score >= 90:
            recommendations.append("Excellent! Your password is very strong.")
        elif score >= 70:
            recommendations.append("Good password strength. Consider minor improvements:")
        else:
            recommendations.append("Your password needs improvement:")
        
        if len(password) < 12:
            recommendations.append("• Increase length to at least 12 characters")
        
        if not criteria['lowercase']:
            recommendations.append("• Add lowercase letters")
        if not criteria['uppercase']:
            recommendations.append("• Add uppercase letters")
        if not criteria['numbers']:
            recommendations.append("• Add numbers")
        if not criteria['special']:
            recommendations.append("• Add special characters (!@#$%^&*)")
        
        if not criteria['no_common']:
            recommendations.append("• Avoid common passwords")
        
        if not criteria['no_patterns']:
            recommendations.append("• Avoid predictable patterns and sequences")
        
        if criteria['entropy'] < 50:
            recommendations.append("• Use more random combinations of characters")
        
        if score >= 90:
            recommendations.append("• Consider using a password manager")
            recommendations.append("• Enable two-factor authentication when available")
        
        self.recommendations_text.config(state=tk.NORMAL)
        self.recommendations_text.delete(1.0, tk.END)
        self.recommendations_text.insert(tk.END, '\n'.join(recommendations))
        self.recommendations_text.config(state=tk.DISABLED)
    
    def generate_password(self):
        """Generate a strong password"""
        # Character sets
        lowercase = string.ascii_lowercase
        uppercase = string.ascii_uppercase
        digits = string.digits
        special = "!@#$%^&*()_+-=[]{}|;:,.<>?"
        
        # Ensure at least one character from each set
        password_chars = [
            secrets.choice(lowercase),
            secrets.choice(uppercase),
            secrets.choice(digits),
            secrets.choice(special)
        ]
        
        # Fill the rest with random characters
        all_chars = lowercase + uppercase + digits + special
        for _ in range(12):  # Total length of 16
            password_chars.append(secrets.choice(all_chars))
        
        # Shuffle the password
        secrets.SystemRandom().shuffle(password_chars)
        generated_password = ''.join(password_chars)
        
        # Set the generated password
        self.password_var.set(generated_password)
    
    def reset_display(self):
        """Reset all displays"""
        self.strength_progress['value'] = 0
        self.strength_label.config(text="Enter a password to analyze", style="TLabel")
        self.score_label.config(text="Score: 0/100")
        
        # Reset criteria
        for key, label in self.criteria_labels.items():
            current_text = label['text']
            new_text = f"✗ {current_text[2:]}"
            label.config(text=new_text, style="TLabel")
        
        # Clear analysis and recommendations
        self.analysis_text.config(state=tk.NORMAL)
        self.analysis_text.delete(1.0, tk.END)
        self.analysis_text.config(state=tk.DISABLED)
        
        self.recommendations_text.config(state=tk.NORMAL)
        self.recommendations_text.delete(1.0, tk.END)
        self.recommendations_text.config(state=tk.DISABLED)

def main():
    root = tk.Tk()
    app = PasswordStrengthAnalyzer(root)
    root.mainloop()

if __name__ == "__main__":
    main()