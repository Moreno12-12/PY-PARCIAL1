from flask import Flask, render_template, request, redirect, url_for

from src.controllers.link_controller import DuplicateLinkError, LinkController


app = Flask(__name__)
controller = LinkController()


@app.route("/", methods=["GET", "POST"])
def home():
    """Home page: create a new shortened link."""
    short_url = None
    message = None
    message_type = None

    if request.method == "POST":
        original_url = (request.form.get("original_url") or "").strip()
        image_url = (request.form.get("image_url") or "").strip()
        description = (request.form.get("description") or "").strip()

        if original_url:
            try:
                short_code = controller.create_link(original_url, image_url, description)
                short_url = url_for("redirect_short", short_code=short_code, _external=True)
                message = "Enlace acortado con éxito."
                message_type = "success"
            except DuplicateLinkError as ex:
                short_url = url_for("redirect_short", short_code=ex.args[0], _external=True)
                message = "Ya existe un enlace corto para esa URL."
                message_type = "warning"
        else:
            message = "Ingresa una URL válida."
            message_type = "error"

    return render_template(
        "home.html",
        short_url=short_url,
        message=message,
        message_type=message_type,
    )


@app.route("/enlaces")
def enlaces():
    """List saved links."""
    links = controller.list_links()
    return render_template("enlaces.html", links=links)


@app.route("/<short_code>")
def redirect_short(short_code: str):
    """Redirect short link to the original URL."""
    original_url = controller.get_original_url(short_code)
    if original_url:
        return redirect(original_url)
    return "Enlace no encontrado", 404


if __name__ == "__main__":
    app.run(debug=True)
