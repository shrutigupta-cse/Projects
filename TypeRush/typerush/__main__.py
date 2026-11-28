import click

from typerush.branding import (
    APP_NAME,
    APP_VERSION,
    ORIGINAL_NAME,
    ORIGINAL_VERSION,
)


@click.group(
    help=f"{APP_NAME} - a typing speed tester for your terminal (based on {ORIGINAL_NAME}).",
    context_settings={"help_option_names": ["-h", "--help"]},
    invoke_without_command=True,
)
@click.option(
    "--version",
    "-v",
    is_flag=True,
    help="Show version and exit.",
)
@click.pass_context
def main(ctx, version: bool) -> None:
    if version:
        return print(
            f"{APP_NAME} v{APP_VERSION} (based on {ORIGINAL_NAME} v{ORIGINAL_VERSION})"
        )

    if ctx.invoked_subcommand is None:
        from typerush.ui.tui import TypeRush

        TypeRush().run()


@main.command(help=f"Add a language to {APP_NAME}")
@click.argument("name")
def add(name: str) -> None:
    from typerush.src.plugins.add_language import AddLanguage

    AddLanguage().add(name)


if __name__ == "__main__":
    main()
