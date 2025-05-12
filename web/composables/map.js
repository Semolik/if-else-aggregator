function createColoredMarkerIcon(color) {
    return L.divIcon({
        className: "custom-marker",
        html: `
      <svg viewBox="0 0 24 24" style="width: 48px; height: 48px;">
        <path
          d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5c-1.38 0-2.5-1.12-2.5-2.5S10.62 6.5 12 6.5s2.5 1.12 2.5 2.5-1.12 2.5-2.5 2.5z"
          fill="${color}" />
      </svg>
    `,
        iconSize: [24, 24],
        iconAnchor: [12, 24],
    });
}
function createAnimatedMarkerIcon(colors = ["white", "red"], duration = "1s") {
    // Добавляем первый цвет в конец для плавного зацикливания
    const loopedColors = [...colors, colors[0]];

    const keyframeSteps = loopedColors
        .map((color, i, arr) => {
            const percent = (i / (arr.length - 1)) * 100;
            return `${percent.toFixed(2)}% { fill: ${color}; }`;
        })
        .join("\n");

    const animationCSS = `
    @keyframes colorPulse {
        ${keyframeSteps}
    }
    .animated-fill {
        animation: colorPulse ${duration} linear infinite;
    }
  `;

    return L.divIcon({
        className: "custom-marker",
        html: `
      <svg viewBox="0 0 24 24" style="width: 48px; height: 48px;">
        <defs>
          <style>
            <![CDATA[
              ${animationCSS}
            ]]>
          </style>
        </defs>
        <path 
          d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5c-1.38 0-2.5-1.12-2.5-2.5S10.62 6.5 12 6.5s2.5 1.12 2.5 2.5-1.12 2.5-2.5 2.5z"
          class="animated-fill" 
          />
      </svg>
    `,
        iconSize: [24, 24],
        iconAnchor: [12, 24],
    });
}

export { createColoredMarkerIcon, createAnimatedMarkerIcon };
