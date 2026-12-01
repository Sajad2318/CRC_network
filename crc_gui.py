import tkinter as tk
from tkinter import ttk


# ---------------------------------------------------------------- CRC logic
def parse_bits(text, name="data"):
    text = text.strip().replace(" ", "")
    if not text or any(ch not in "01" for ch in text):
        raise ValueError(f"The {name} must contain only 0 and 1.")
    return text


def poly_to_binary(text):
    """Turn a polynomial like 'x^4 + x^3 + 1' into a binary string like '11001'."""
    sup = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")
    clean = text.lower().replace(" ", "").replace("**", "^").translate(sup)
    degrees = set()
    for term in clean.split("+"):
        if term == "1":
            degrees.add(0)
        elif term == "x":
            degrees.add(1)
        elif term.startswith("x") and term[1:].lstrip("^").isdigit():
            degrees.add(int(term[1:].lstrip("^")))
        else:
            raise ValueError(f"Cannot understand the term '{term}'. "
                             "Write the function like: x^4 + x^3 + 1")
    return "".join("1" if d in degrees else "0" for d in range(max(degrees), -1, -1))


def parse_generator(text):
    text = text.strip()
    if not text:
        raise ValueError("Enter the generator function G(x).")
    if all(ch in "01 " for ch in text):          # plain binary is also accepted
        gen = text.replace(" ", "")
    else:
        gen = poly_to_binary(text)
    if len(gen) < 2 or gen[0] != "1":
        raise ValueError("The generator must have degree 1 or higher (example: x^4 + x^3 + 1).")
    return gen


def mod2_divide(dividend, generator):
    """Modulo-2 division. Returns (remainder, list of step strings)."""
    n = len(generator)
    if len(dividend) < n:
        raise ValueError("The data is shorter than the generator.")
    steps, current = [], dividend[:n]
    for k, i in enumerate(range(n, len(dividend) + 1), start=1):
        xor_with = generator if current[0] == "1" else "0" * n
        result = "".join("1" if a != b else "0" for a, b in zip(current, xor_with))
        steps.append(f"Step {k}: {current} XOR {xor_with} = {result}")
        current = result[1:] + dividend[i] if i < len(dividend) else result
    return current[1:], steps


# ---------------------------------------------------------------------- GUI
class CRCApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CRC Calculator - Sender & Receiver")
        self.geometry("720x680")
        self.minsize(640, 600)

        self.sent_gen = None
        self.sent_crc = None
        self.sent_data = None
        self.sent_frame = None

        pad = {"padx": 10, "pady": 4}

        # Generator
        gf = ttk.LabelFrame(self, text="Generator")
        gf.pack(fill="x", padx=10, pady=(10, 4))
        ttk.Label(gf, text="G(x) =").grid(row=0, column=0, **pad)
        self.gen_var = tk.StringVar(value="x^4 + x^3 + 1")
        ge = ttk.Entry(gf, textvariable=self.gen_var, width=30)
        ge.grid(row=0, column=1, sticky="w", **pad)
        self.gen_bin_var = tk.StringVar(value="")
        ttk.Label(gf, textvariable=self.gen_bin_var, foreground="#1F3864").grid(
            row=0, column=2, sticky="w", **pad)
        ttk.Label(gf, text="Example: x^4 + x^3 + 1   (plain binary like 11001 also works)",
                  foreground="gray").grid(row=1, column=0, columnspan=3, sticky="w", padx=10)
        self.gen_var.trace_add("write", lambda *_: self.update_gen_preview())
        self.update_gen_preview()

        # Sender
        sf = ttk.LabelFrame(self, text="Sender")
        sf.pack(fill="x", padx=10, pady=4)
        ttk.Label(sf, text="Data bits M(x):").grid(row=0, column=0, **pad)
        self.data_var = tk.StringVar(value="11100110")
        ttk.Entry(sf, textvariable=self.data_var, width=30).grid(row=0, column=1, sticky="w", **pad)
        ttk.Button(sf, text="Calculate CRC", command=self.do_sender).grid(row=0, column=2, **pad)
        self.sender_out = tk.StringVar(value="")
        ttk.Label(sf, textvariable=self.sender_out, font=("Consolas", 10, "bold")).grid(
            row=1, column=0, columnspan=3, sticky="w", padx=10, pady=(0, 6))

        # Receiver
        rf = ttk.LabelFrame(self, text="Receiver")
        rf.pack(fill="x", padx=10, pady=4)
        ttk.Label(rf, text="Received bits:").grid(row=0, column=0, **pad)
        self.recv_var = tk.StringVar()
        ttk.Entry(rf, textvariable=self.recv_var, width=30).grid(row=0, column=1, sticky="w", **pad)
        ttk.Button(rf, text="Check", command=self.do_receiver).grid(row=0, column=2, **pad)
        ttk.Button(rf, text="Copy sent frame", command=self.copy_sent).grid(row=0, column=3, **pad)
        self.full_frame = tk.BooleanVar(value=False)
        ttk.Checkbutton(rf, text="I am entering the full frame (data + CRC)",
                        variable=self.full_frame).grid(row=1, column=0, columnspan=4,
                                                       sticky="w", padx=10, pady=(0, 6))

        # Result
        self.result_var = tk.StringVar(value="")
        self.result_lbl = tk.Label(self, textvariable=self.result_var,
                                   font=("Arial", 12, "bold"), pady=6)
        self.result_lbl.pack(fill="x", padx=10)

        # Steps
        stf = ttk.LabelFrame(self, text="Division steps")
        stf.pack(fill="both", expand=True, padx=10, pady=4)
        self.steps = tk.Text(stf, font=("Consolas", 10), height=12, state="disabled", wrap="none")
        sb = ttk.Scrollbar(stf, command=self.steps.yview)
        self.steps.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.steps.pack(fill="both", expand=True, padx=4, pady=4)

        ttk.Button(self, text="Clear all", command=self.clear_all).pack(pady=(2, 10))

    # ---- helpers
    def update_gen_preview(self):
        try:
            g = parse_generator(self.gen_var.get())
            self.gen_bin_var.set(f"= {g}  (degree {len(g) - 1})")
        except ValueError:
            self.gen_bin_var.set("")

    def write_steps(self, lines):
        self.steps.configure(state="normal")
        self.steps.delete("1.0", "end")
        self.steps.insert("end", "\n".join(lines))
        self.steps.configure(state="disabled")

    def show_result(self, text, color):
        self.result_var.set(text)
        self.result_lbl.configure(fg=color)

    # ---- actions
    def do_sender(self):
        try:
            gen = parse_generator(self.gen_var.get())
            data = parse_bits(self.data_var.get(), "data")
            r = len(gen) - 1
            padded = data + "0" * r
            crc, steps = mod2_divide(padded, gen)
        except ValueError as e:
            self.show_result(str(e), "#C00000")
            return
        self.sent_gen, self.sent_crc, self.sent_data = gen, crc, data
        self.sent_frame = data + crc
        self.sender_out.set(f"CRC = {crc}     Frame sent = {self.sent_frame}")
        self.write_steps([f"SENDER: G(x) = {gen}, data + {r} zeros = {padded}", ""] + steps +
                         ["", f"Remainder (CRC) = {crc}", f"Frame sent = {self.sent_frame}"])
        self.show_result("CRC calculated.", "#1F3864")

    def copy_sent(self):
        if not self.sent_frame:
            self.show_result("Calculate the sender CRC first.", "#C00000")
            return
        self.recv_var.set(self.sent_frame)
        self.full_frame.set(True)

    def do_receiver(self):
        try:
            if self.full_frame.get():
                gen = parse_generator(self.gen_var.get())
                frame = parse_bits(self.recv_var.get(), "received frame")
                note = []
            else:
                if self.sent_crc is None:
                    raise ValueError("Calculate the sender CRC first (or tick the full-frame box).")
                gen = self.sent_gen
                received = parse_bits(self.recv_var.get(), "received data")
                frame = received + self.sent_crc
                note = []
                if len(received) != len(self.sent_data):
                    note = [f"Note: sender sent {len(self.sent_data)} bits but receiver got "
                            f"{len(received)}.", ""]
            remainder, steps = mod2_divide(frame, gen)
        except ValueError as e:
            self.show_result(str(e), "#C00000")
            return
        self.write_steps(note + [f"RECEIVER: G(x) = {gen}, frame = {frame}", ""] + steps +
                         ["", f"Remainder = {remainder}"])
        if set(remainder) == {"0"}:
            self.show_result("Remainder is all 0  ->  NO ERROR detected. The data is correct.",
                             "#2E7D32")
        else:
            self.show_result("Remainder is not 0  ->  ERROR detected. The data has a problem.",
                             "#C00000")

    def clear_all(self):
        self.data_var.set("")
        self.recv_var.set("")
        self.sender_out.set("")
        self.result_var.set("")
        self.full_frame.set(False)
        self.sent_gen = self.sent_crc = self.sent_data = self.sent_frame = None
        self.write_steps([])


if __name__ == "__main__":
    CRCApp().mainloop()
