import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

import {
  chartWrapperStyle,
  chartTitleStyle,
  tooltipBoxStyle,
  tooltipLabelStyle,
  tooltipRowStyle,
  tooltipMutedStyle,
  tooltipValueStyle,
  formatChartValue,
} from "./chartTheme";

function LineChartWidget({
  title,
  data,
  xKey = "name",
  yKey = "value",
}) {
  if (!data?.length) return null;

  return (
    <div style={chartWrapperStyle}>
      {title && (
        <h4 style={chartTitleStyle}>
          {title}
        </h4>
      )}

      <ResponsiveContainer
        width="100%"
        height={320}
      >
        <LineChart
          data={data}
          margin={{
            top: 12,
            right: 16,
            left: 4,
            bottom: 4,
          }}
        >
          <CartesianGrid
            stroke="rgba(255,255,255,0.06)"
            strokeDasharray="3 3"
          />

          <XAxis
            dataKey={xKey}
            tick={{
              fill:
                "var(--text-muted)",
              fontSize: 11,
            }}
            axisLine={{
              stroke:
                "rgba(255,255,255,0.1)",
            }}
            tickLine={false}
          />

          <YAxis
            tick={{
              fill:
                "var(--text-muted)",
              fontSize: 11,
            }}
            axisLine={false}
            tickLine={false}
            width={48}
            tickFormatter={(v) =>
              formatChartValue(v)
            }
          />

          <Tooltip
            content={
              <LineTooltip
                xKey={xKey}
                yKey={yKey}
              />
            }
          />

          <Line
            type="monotone"
            dataKey={yKey}
            stroke="#00D4FF"
            strokeWidth={3}
            dot={false}
            activeDot={{
              r: 5,
            }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

function LineTooltip({
  active,
  payload,
}) {
  if (
    !active ||
    !payload?.length
  )
    return null;

  const item =
    payload[0];

  return (
    <div style={tooltipBoxStyle}>
      <p style={tooltipLabelStyle}>
        {item.payload.name ||
          item.payload.Date}
      </p>

      <div style={tooltipRowStyle}>
        <span
          style={
            tooltipMutedStyle
          }
        >
          Value
        </span>

        <span
          style={{
            ...tooltipValueStyle,
            color:
              "#00D4FF",
          }}
        >
          {formatChartValue(
            item.value
          )}
        </span>
      </div>
    </div>
  );
}

export default LineChartWidget;
