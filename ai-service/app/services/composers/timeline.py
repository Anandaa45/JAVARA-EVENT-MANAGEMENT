from datetime import date

from PIL import Image, ImageChops, ImageColor, ImageDraw

from app.schemas.poster_v2 import TimelineContent, TimelineDay, TimelineSession
from app.services.composers.editorial_config import (
    COLORS,
    LOGO_RULE_GAP,
    LOGO_RULE_WIDTH,
    TIMELINE_BACKGROUND_DARKNESS,
    TIMELINE_DATE_COLUMN_WIDTH,
    TIMELINE_DAY_GAP,
    TIMELINE_FONT_SIZES,
    TIMELINE_LAYOUT,
    TIMELINE_MAX_SESSION_HEIGHT,
    TIMELINE_MIN_SESSION_HEIGHT,
)
from app.services.composers.editorial_renderer import EditorialRenderer

DAY_NAMES = ("SENIN", "SELASA", "RABU", "KAMIS", "JUMAT", "SABTU", "MINGGU")
MONTH_NAMES = (
    "JANUARI", "FEBRUARI", "MARET", "APRIL", "MEI", "JUNI",
    "JULI", "AGUSTUS", "SEPTEMBER", "OKTOBER", "NOVEMBER", "DESEMBER",
)


class TimelineComposer:
    """Render the event schedule for the second Poster V2 carousel slide."""

    def __init__(self, renderer: EditorialRenderer | None = None) -> None:
        self.renderer = renderer if renderer is not None else EditorialRenderer()

    @staticmethod
    def format_date(value: date) -> tuple[str, str, str]:
        return (
            DAY_NAMES[value.weekday()],
            str(value.day),
            f"{MONTH_NAMES[value.month - 1]} {value.year}",
        )

    def compose(
        self,
        content: TimelineContent,
        background: Image.Image,
        logo: Image.Image,
        light_logo_plate: bool = False,
    ) -> Image.Image:
        left, top, right, _ = TIMELINE_LAYOUT["content"]
        session_height = self.calculate_session_height(content)
        canvas = self.renderer.prepare_background(background)
        overlay = Image.new("RGB", canvas.size, COLORS["background"])
        canvas = self.renderer.apply_vignette(
            Image.blend(canvas, overlay, TIMELINE_BACKGROUND_DARKNESS)
        )
        self.renderer.draw_frame(canvas)
        draw = ImageDraw.Draw(canvas, "RGBA")
        frame_color = ImageColor.getrgb(COLORS["frame"])
        logo_bottom = self.renderer.place_logo(
            canvas, logo, TIMELINE_LAYOUT["logo"], light_plate=light_logo_plate
        )
        rule_y = logo_bottom + LOGO_RULE_GAP
        rule_x = (canvas.width - LOGO_RULE_WIDTH) // 2
        draw.line((rule_x, rule_y, rule_x + LOGO_RULE_WIDTH, rule_y), fill=(*frame_color, 180))
        self.renderer.draw_fitted_text(
            canvas, "EVENT TIMELINE", TIMELINE_LAYOUT["heading"], "heading",
            TIMELINE_FONT_SIZES["heading"], 36, COLORS["heading"],
        )
        self.renderer.draw_fitted_text(
            canvas, content.event_title.upper(), TIMELINE_LAYOUT["event_title"],
            "editorial_semibold", TIMELINE_FONT_SIZES["event_title"], 18, COLORS["gold"],
        )

        y = top
        for day in content.days:
            draw.line((left, y, right, y), fill=(*frame_color, 120))
            self._render_day(canvas, day, (left, y, right, y + session_height))
            y += len(day.sessions) * session_height + TIMELINE_DAY_GAP

        self._render_footer(canvas, content)
        return canvas

    @staticmethod
    def calculate_session_height(content: TimelineContent) -> int:
        _, top, _, bottom = TIMELINE_LAYOUT["content"]
        available_height = bottom - top
        total_sessions = sum(len(day.sessions) for day in content.days)
        day_gaps = (len(content.days) - 1) * TIMELINE_DAY_GAP
        session_height = (available_height - day_gaps) // total_sessions
        if session_height < TIMELINE_MIN_SESSION_HEIGHT:
            raise ValueError(
                f"Timeline layout cannot fit {total_sessions} sessions across "
                f"{len(content.days)} day groups."
            )
        return min(session_height, TIMELINE_MAX_SESSION_HEIGHT)

    def _render_day(
        self,
        canvas: Image.Image,
        day: TimelineDay,
        first_row: tuple[int, int, int, int],
    ) -> None:
        left, y, right, bottom = first_row
        height = bottom - y
        session_x = left + TIMELINE_DATE_COLUMN_WIDTH
        if day.date is not None:
            self._render_date(canvas, day.date, (left, y, session_x - 20, bottom))

        draw = ImageDraw.Draw(canvas, "RGBA")
        gold = ImageColor.getrgb(COLORS["gold"])
        for session in day.sessions:
            draw.line((session_x, y + 8, session_x, y + height - 8), fill=(*gold, 135), width=2)
            self._render_session(canvas, session, (session_x + 18, y + 6, right, y + height - 6))
            y += height

    def _render_date(
        self,
        canvas: Image.Image,
        value: date,
        box: tuple[int, int, int, int],
    ) -> None:
        left, top, right, bottom = box
        day, number, month = self.format_date(value)
        number_bottom = min(top + 106, bottom - 25)
        self.renderer.draw_fitted_text(
            canvas, day, (left, top + 6, right, top + 26), "body_bold",
            TIMELINE_FONT_SIZES["day_name"], 12, COLORS["gold"], "left",
        )
        self.renderer.draw_fitted_text(
            canvas, number, (left, top + 28, right, number_bottom), "editorial_bold",
            TIMELINE_FONT_SIZES["day_number"], 28, COLORS["heading"], "left",
        )
        self.renderer.draw_fitted_text(
            canvas, month, (left, number_bottom + 2, right, number_bottom + 24), "body_semibold",
            TIMELINE_FONT_SIZES["month"], 12, COLORS["gold"], "left",
        )

    def _render_session(
        self,
        canvas: Image.Image,
        session: TimelineSession,
        box: tuple[int, int, int, int],
    ) -> None:
        left, top, right, bottom = box
        if session.time:
            self.renderer.draw_fitted_text(
                canvas, session.time, (left, top, right, top + 20), "body_bold",
                TIMELINE_FONT_SIZES["session_time"], 12, COLORS["gold"], "left",
            )
            top += 22

        title_bottom = bottom
        if session.description:
            title_bottom -= max(30, (bottom - top) // 3)
        title_box = (left, top, right, title_bottom)
        title_background = canvas.crop(title_box) if session.description else None
        try:
            self.renderer.draw_fitted_text(
                canvas, session.title, title_box, "editorial_bold",
                TIMELINE_FONT_SIZES["session_title"], 20, COLORS["heading"], "left",
                vertical_alignment="top",
            )
            if title_background is not None:
                with canvas.crop(title_box) as rendered_title:
                    title_ink = ImageChops.difference(title_background, rendered_title).getbbox()
                description_top = (top + title_ink[3] if title_ink else title_bottom) + 6
                self.renderer.draw_fitted_text(
                    canvas, session.description, (left, description_top, right, bottom), "body",
                    TIMELINE_FONT_SIZES["session_description"], 13, COLORS["body"], "left",
                    vertical_alignment="top",
                )
        finally:
            if title_background is not None:
                title_background.close()

    def _render_footer(self, canvas: Image.Image, content: TimelineContent) -> None:
        if not (content.location or content.contact):
            return

        left, _, right, bottom = TIMELINE_LAYOUT["content"]
        ImageDraw.Draw(canvas, "RGBA").line(
            (left, bottom + 20, right, bottom + 20),
            fill=(*ImageColor.getrgb(COLORS["frame"]), 120),
        )
        for area, label, value, alignment in (
            ("location", "LOKASI", content.location, "left"),
            ("reservation", "RESERVASI", content.contact, "right"),
        ):
            if value:
                self.renderer.draw_fitted_text(
                    canvas, f"{label}\n{value}", TIMELINE_LAYOUT[area], "body_semibold",
                    TIMELINE_FONT_SIZES["footer"], 14, COLORS["body"], alignment,
                    vertical_alignment="top",
                )
