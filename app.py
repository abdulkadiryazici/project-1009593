from flask import Flask


# Create the Flask application.
# Flask uygulamasını oluşturur.
app = Flask(__name__)


@app.route("/")
def home():
    """Show a simple response on the home page.
    Ana sayfada basit bir yanıt gösterir.
    """

    # Send this text to the browser.
    # Bu metni tarayıcıya gönderir.
    return "Library Lending System is running."