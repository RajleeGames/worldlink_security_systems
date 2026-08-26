from pathlib import Path

from django.conf import settings
from django.core.management.base import (
    BaseCommand,
    CommandError,
)
from PIL import Image, ImageColor


class Command(BaseCommand):
    help = (
        "Generate favicon, Apple, Android, "
        "maskable and Open Graph images "
        "from a PNG logo."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--source",
            required=True,
            help=(
                "PNG logo path relative to BASE_DIR "
                "or an absolute path."
            ),
        )

        parser.add_argument(
            "--output",
            default="static/seo",
            help=(
                "Output directory relative "
                "to BASE_DIR."
            ),
        )

        parser.add_argument(
            "--background",
            default="#07111f",
            help=(
                "Background colour used for "
                "the maskable icon."
            ),
        )

    def handle(
        self,
        *args,
        **options,
    ):
        source = Path(
            options["source"]
        )

        if not source.is_absolute():
            source = (
                Path(settings.BASE_DIR)
                / source
            )

        if not source.exists():
            raise CommandError(
                f"Logo file was not found: {source}"
            )

        output = Path(
            options["output"]
        )

        if not output.is_absolute():
            output = (
                Path(settings.BASE_DIR)
                / output
            )

        output.mkdir(
            parents=True,
            exist_ok=True,
        )

        try:
            logo = Image.open(
                source
            ).convert("RGBA")
        except Exception as exc:
            raise CommandError(
                f"Could not open logo: {exc}"
            ) from exc

        resampling = (
            Image.Resampling.LANCZOS
        )

        def contain(
            size,
            padding=0.08,
            background=(
                255,
                255,
                255,
                0,
            ),
        ):
            canvas = Image.new(
                "RGBA",
                (
                    size,
                    size,
                ),
                background,
            )

            available = max(
                1,
                int(
                    size
                    * (
                        1
                        - (
                            padding
                            * 2
                        )
                    )
                ),
            )

            fitted = logo.copy()

            fitted.thumbnail(
                (
                    available,
                    available,
                ),
                resampling,
            )

            x = (
                size
                - fitted.width
            ) // 2

            y = (
                size
                - fitted.height
            ) // 2

            canvas.alpha_composite(
                fitted,
                (
                    x,
                    y,
                ),
            )

            return canvas

        contain(
            16,
            padding=0.02,
        ).save(
            output
            / "favicon-16x16.png"
        )

        contain(
            32,
            padding=0.02,
        ).save(
            output
            / "favicon-32x32.png"
        )

        contain(
            180,
            padding=0.08,
        ).save(
            output
            / "apple-touch-icon.png"
        )

        contain(
            192,
            padding=0.08,
        ).save(
            output
            / "icon-192.png"
        )

        contain(
            512,
            padding=0.08,
        ).save(
            output
            / "icon-512.png"
        )

        mask_background = (
            ImageColor.getrgb(
                options["background"]
            )
            + (255,)
        )

        contain(
            512,
            padding=0.20,
            background=mask_background,
        ).save(
            output
            / "icon-maskable-512.png"
        )

        favicon_source = contain(
            64,
            padding=0.04,
        )

        favicon_source.save(
            output
            / "favicon.ico",
            format="ICO",
            sizes=[
                (
                    16,
                    16,
                ),
                (
                    32,
                    32,
                ),
                (
                    48,
                    48,
                ),
                (
                    64,
                    64,
                ),
            ],
        )

        og = Image.new(
            "RGB",
            (
                1200,
                630,
            ),
            "#f4f7f9",
        )

        og_logo = logo.copy()

        og_logo.thumbnail(
            (
                620,
                380,
            ),
            resampling,
        )

        x = (
            1200
            - og_logo.width
        ) // 2

        y = (
            630
            - og_logo.height
        ) // 2

        og.paste(
            og_logo,
            (
                x,
                y,
            ),
            og_logo,
        )

        og.save(
            output
            / "og-default.png",
            quality=90,
            optimize=True,
        )

        self.stdout.write(
            self.style.SUCCESS(
                (
                    "Icons created in: "
                    f"{output}"
                )
            )
        )
