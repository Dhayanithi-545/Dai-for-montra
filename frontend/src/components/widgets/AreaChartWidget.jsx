import {
  AreaChart,
  Area,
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

function AreaChartWidget({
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
        <AreaChart
          data={data}
          margin={{
            top: 12,
            right: 16,
            left: 4,
            bottom: 4,
          }}
        >
          <defs>
            <linearGradient
              id="colorArea"
              x1="0"
              y1="0"
              x2="0"
              y2="1"
            >
              <stop
                offset="5%"
                stopColor="#00D4FF"
                stopOpacity={0.6}
              />
              <stop
                offset="95%"
                stopColor="#00D4FF"
                stopOpacity={0.05}
              />
            </linearGradient>
          </defs>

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
              <AreaTooltip />
            }
          />

          <Area
            type="monotone"
            dataKey={yKey}
            stroke="#00D4FF"
            strokeWidth={3}
            fillOpacity={1}
            fill="url(#colorArea)"
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}

function AreaTooltip({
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
        {item.payload.Date ||
          item.payload.name}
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

export default AreaChartWidget;
