"""Smart visualization generation for AIRA."""

from statistics import mean

from app.services.gemini_service import GeminiService


class VisualizationService:

    @classmethod
    def generate_widgets(
        cls,
        tool_outputs: list,
        plan: dict
    ) -> list:

        widgets = []

        for output in tool_outputs:

            result = output.get(
                "result",
                {}
            )

            if (
                not result
                or result.get("status")
                != "success"
            ):
                continue

            rows = result.get(
                "rows",
                []
            )

            schema = result.get(
                "schema",
                []
            )

            if not rows:
                continue

            # Detect telemetry dataset
            if cls._is_telematics_result(
                schema
            ):

                widgets.extend(
                    cls._build_telematics_dashboard(
                        rows
                    )
                )

                continue

            # KPI widgets
            widgets.extend(
                cls._build_kpi_widgets(
                    rows
                )
            )

            chart_type = (
                cls._detect_chart_type(
                    rows,
                    schema
                )
            )

            x_key, y_key = (
                cls._extract_axis_keys(
                    rows
                )
            )

            title = cls._generate_title(
                x_key,
                y_key
            )

            if (
                chart_type
                == "bar_chart"
            ):

                widgets.append(
                    cls._build_bar_chart(
                        title,
                        rows,
                        x_key,
                        y_key
                    )
                )

            elif (
                chart_type
                == "area_chart"
            ):

                widgets.append(
                    cls._build_area_chart(
                        title,
                        rows,
                        x_key,
                        y_key
                    )
                )

            elif (
                chart_type
                == "line_chart"
            ):

                widgets.append(
                    cls._build_line_chart(
                        title,
                        rows,
                        x_key,
                        y_key
                    )
                )

            elif (
                chart_type
                == "pie_chart"
            ):

                widgets.append(
                    cls._build_pie_chart(
                        title,
                        rows,
                        x_key,
                        y_key
                    )
                )

            # Always include table
            # widgets.append(
            #     cls._build_table(
            #         rows
            #     )
            # )

        return widgets[:12]

    @classmethod
    def _detect_chart_type(
        cls,
        rows,
        schema
    ):

        columns = [
            s["name"].lower()
            for s in schema
        ]

        if len(rows) == 1:
            return None

        if any(
            word in " ".join(columns)
            for word in [
                "date",
                "month",
                "year",
                "time"
            ]
        ):
            if any(
                word in " ".join(columns)
                for word in [
                    "speed",
                    "distance",
                    "range",
                    "charging",
                    "battery",
                    "temperature"
                ]
            ):
                return "area_chart"

            return "line_chart"

        if any(
            word in " ".join(columns)
            for word in [
                "share",
                "percentage",
                "distribution",
                "market"
            ]
        ):
            return "pie_chart"

        return "bar_chart"

    @classmethod
    def _extract_axis_keys(
        cls,
        rows
    ):

        first_row = rows[0]

        string_keys = []
        numeric_keys = []

        for key, value in first_row.items():

            if isinstance(
                value,
                str
            ):
                string_keys.append(
                    key
                )

            elif isinstance(
                value,
                (
                    int,
                    float
                )
            ):
                numeric_keys.append(
                    key
                )

        x_key = (
            string_keys[0]
            if string_keys
            else list(
                first_row.keys()
            )[0]
        )

        y_key = (
            numeric_keys[0]
            if numeric_keys
            else list(
                first_row.keys()
            )[-1]
        )

        return (
            x_key,
            y_key
        )

    @classmethod
    def _build_kpi_widgets(
        cls,
        rows
    ):

        if not rows:
            return []

        first_row = rows[0]

        kpis = []

        for key, value in (
            first_row.items()
        ):

            if isinstance(
                value,
                (
                    int,
                    float
                )
            ):

                kpis.append({
                    "type": "kpi",
                    "title":
                        key.replace(
                            "_",
                            " "
                        ).title(),
                    "value":
                        f"{value:,}"
                })

        return kpis[:4]

    @classmethod
    def _build_bar_chart(
        cls,
        title,
        rows,
        x_key,
        y_key
    ):

        return {
            "type":
                "bar_chart",

            "title":
                title,

            "data":
                rows,

            "xKey":
                x_key,

            "yKey":
                y_key,
        }

    @classmethod
    def _build_area_chart(
        cls,
        title,
        rows,
        x_key,
        y_key
    ):

        return {
            "type":
                "area_chart",

            "title":
                title,

            "data":
                rows,

            "xKey":
                x_key,

            "yKey":
                y_key,
        }

    @classmethod
    def _build_line_chart(
        cls,
        title,
        rows,
        x_key,
        y_key
    ):

        return {
            "type":
                "line_chart",

            "title":
                title,

            "data":
                rows,

            "xKey":
                x_key,

            "yKey":
                y_key,
        }

    @classmethod
    def _build_pie_chart(
        cls,
        title,
        rows,
        x_key,
        y_key
    ):

        return {
            "type":
                "pie_chart",

            "title":
                title,

            "data":
                rows,

            "nameKey":
                x_key,

            "valueKey":
                y_key,
        }

    @classmethod
    def _build_table(
        cls,
        rows
    ):

        return {
            "type":
                "table",

            "title":
                "Underlying Data",

            "columns":
                list(
                    rows[0].keys()
                ),

            "rows":
                rows[:50]
        }

    @classmethod
    def _is_telematics_result(
        cls,
        schema
    ):

        column_names = {
            col["name"]
            for col in schema
        }

        telemetry_fields = {
            "Distance_Travelled_km",
            "Average_Speed",
            "Range_km",
            "Charging_duration_min",
            "Date"
        }

        return bool(
            telemetry_fields
            &
            column_names
        )

    @classmethod
    def _build_telematics_dashboard(
        cls,
        rows
    ):

        widgets = []

        avg_distance = mean([
            r.get(
                "Distance_Travelled_km",
                0
            )
            for r in rows
        ])

        avg_speed = mean([
            r.get(
                "Average_Speed",
                0
            )
            for r in rows
        ])

        avg_range = mean([
            r.get(
                "Range_km",
                0
            )
            for r in rows
        ])

        avg_charge = mean([
            r.get(
                "Charging_duration_min",
                0
            )
            for r in rows
        ])

        widgets.extend([
            {
                "type":
                    "kpi",
                "title":
                    "Avg Distance",
                "value":
                    f"{avg_distance:.1f} km"
            },
            {
                "type":
                    "kpi",
                "title":
                    "Avg Speed",
                "value":
                    f"{avg_speed:.1f} km/h"
            },
            {
                "type":
                    "kpi",
                "title":
                    "Avg Range",
                "value":
                    f"{avg_range:.1f} km"
            },
            {
                "type":
                    "kpi",
                "title":
                    "Avg Charging",
                "value":
                    f"{avg_charge:.1f} min"
            }
        ])

        telemetry_charts = [
            (
                "Distance Trend",
                "Distance_Travelled_km"
            ),
            (
                "Speed Trend",
                "Average_Speed"
            ),
            (
                "Range Trend",
                "Range_km"
            ),
            (
                "Charging Trend",
                "Charging_duration_min"
            )
        ]

        for title, y_key in (
            telemetry_charts
        ):

            widgets.append({
                "type":
                    "area_chart",

                "title":
                    title,

                "data":
                    rows,

                "xKey":
                    "Date",

                "yKey":
                    y_key
            })

        #duplicating bro that's why i am not using
        # widgets.append(
        #     cls._build_table(
        #         rows
        #     )
        # )

        return widgets

    @classmethod
    def _generate_title(
        cls,
        x_key,
        y_key
    ):

        return (
            f"{y_key.replace('_', ' ').title()} "
            f"by "
            f"{x_key.replace('_', ' ').title()}"
        )

    @classmethod
    def generate_insights(
        cls,
        tool_outputs,
        plan
    ):

        insights = []

        for output in tool_outputs:

            result = output.get(
                "result",
                {}
            )

            rows = result.get(
                "rows",
                []
            )

            if not rows:
                continue

            first = rows[0]

            if (
                "total_sales"
                in first
            ):

                top = max(
                    rows,
                    key=lambda x:
                    x.get(
                        "total_sales",
                        0
                    )
                )

                insights.append(
                    f"{top.get('State')} "
                    f"leads sales with "
                    f"{top.get('total_sales')} "
                    f"units."
                )

        return insights[:5]