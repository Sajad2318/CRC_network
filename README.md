CRC Calculator
This was my networking course project. The idea was to actually see how CRC works instead of just reading about it. You give it a generator and some binary data, it works out the CRC the way a sender would. Then you feed it whatever the receiver ended up with and it tells you if the data survived the trip.
How it works
On the sender side you stick some zeros on the end of your data — one zero for each degree of the generator. Then you XOR-divide the whole thing by the generator. What's left over is the CRC. You send the data with the CRC attached.
On the receiver side you take everything that arrived (data plus CRC) and XOR-divide it by the same generator. All zeros left over means no error was found. Anything else means something got messed up on the way.
For the generator you can type a polynomial like `x^4 + x^3 + 1` or just write `11001`. The program doesn't care which, it handles both.
Files
`crc_gui.py` — the one with the window
`crc_full.py` — the terminal version
How to run it
Python 3 is all you need, no extra packages.
    python crc_gui.py

If `python` doesn't work on Windows, try `py crc_gui.py`.
Example
Let's say the generator is `x^4 + x^3 + 1` (that's `11001` in binary) and the data is:
    11100110

The CRC comes out to `0010`, so what actually gets sent is `111001100010`.
If the receiver gets exactly that, the remainder at the end is `0000` and the program says no error. Flip one bit somewhere and the remainder won't be all zeros anymore, so it flags an error.
A couple of rules: the generator needs degree 1 or higher and has to start with 1. The data needs to be at least as long as the generator. Spaces in the input get ignored, so you can format things however you like.
Building an .exe
    pip install pyinstaller
    pyinstaller --onefile --windowed crc_gui.py

The exe ends up in the `dist` folder.
Worth keeping in mind
No error detected doesn't mean no error happened. Some errors can cancel each other out, so CRC catches a lot of common patterns but not every single one.
