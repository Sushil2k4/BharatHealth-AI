/** A vector panorama with mirrored banks and a winding river. */
export default function Landscape() {
  return (
    <svg
      className="landscape"
      viewBox="0 0 1300 400"
      preserveAspectRatio="none"
      aria-hidden
    >
      <defs>
        <linearGradient id="sky" x2="0" y2="1">
          <stop stopColor="#f9fcfb" />
          <stop offset=".65" stopColor="#dff3eb" />
          <stop offset="1" stopColor="#fff2ca" />
        </linearGradient>
        <linearGradient id="water" x2="0" y2="1">
          <stop stopColor="#ffeecc" />
          <stop offset=".45" stopColor="#aedbd2" />
          <stop offset="1" stopColor="#66b6ad" />
        </linearGradient>
        <linearGradient id="mist">
          <stop stopColor="white" stopOpacity="0" />
          <stop offset=".4" stopColor="#f8fcfa" />
          <stop offset=".6" stopColor="#f8fcfa" />
          <stop offset="1" stopColor="white" stopOpacity="0" />
        </linearGradient>
        <g id="tree">
          <path
            fill="currentColor"
            d="M0 0L-2-19Q-14-21-9-43Q-4-74 0-74Q5-73 10-39Q14-21 2-19L2 0"
          />
          <path d="M0 0V-55" stroke="#154b46" opacity=".25" strokeWidth="2" />
        </g>
        <g id="house">
          <path d="M0 0V-16L10-25L21-16V0" fill="#fff3cf" />
          <path d="M21 0V-16H43V0" fill="#e4ba7b" />
          <path d="M-3-14L10-27H35L47-14H20L10-23L1-14" fill="#c36e45" />
          <path d="M8 0V-10H13V0M27-5V-11H33V-5" fill="#355c53" />
        </g>
        <path
          id="bird"
          d="M0 0q9-3 16 6Q19-6 30-8Q19-3 17 10Q8 1 0 0"
          fill="#397e79"
        />
        <g id="village">
          <use href="#tree" x="9" y="-6" />
          <use href="#tree" transform="translate(23 -1) scale(.6)" />
          <use href="#house" x="17" y="4" />
          <use href="#house" transform="translate(60 2) scale(.8)" />
          <use href="#tree" transform="translate(93 9) scale(.68)" />
        </g>
      </defs>
      <rect width="1300" height="400" fill="url(#sky)" />
      <circle cx="1094" cy="182" r="77" fill="#ffe7ae" opacity=".45" />
      <circle cx="1094" cy="182" r="56" fill="#ffce79" />
      <path
        fill="#fff"
        opacity=".77"
        d="M902 171q50-2 84-5q28-22 53-1l92 6M42 152l50-7q22-24 51-4l100 11"
      />
      <path
        fill="#c3e1d6"
        d="M0 112Q70 139 137 181T339 232L740 290Q852 181 986 218T1190 160L1300 122V400H0"
      />
      <path
        fill="#98cec3"
        d="M0 155Q89 207 203 210T480 292H728Q858 236 968 248T1166 218L1300 162V400H0"
      />
      <path
        fill="#69b4ab"
        d="M0 173Q64 242 202 252T411 320H870Q995 253 1093 256T1300 197V400H0"
      />
      <path fill="url(#water)" d="M0 300Q650 279 1300 300V400H0" />
      <path
        d="M80 332H413M845 328H1198M1059 314h150M913 369h134M190 309h165"
        stroke="#fff"
        opacity=".6"
        strokeWidth="3"
      />
      <g color="#327e70">
        <use href="#village" transform="translate(98 274) scale(.87)" />
        <use href="#village" transform="translate(1142 275) scale(.84)" />
      </g>
      <path
        fill="#60a483"
        d="M0 238Q144 264 340 304Q101 303 0 292M1300 232Q1090 269 1010 299L1300 310"
      />
      <path
        fill="#398b78"
        d="M0 259Q110 315 300 330Q173 345 0 360M1300 260Q1191 306 1002 340L1300 371"
      />
      {[0, 1].map((side) => (
        <g key={side} transform={side ? "translate(1300 0) scale(-1 1)" : ""}>
          {Array.from({ length: 24 }, (_, i) => (
            <use
              key={i}
              href="#tree"
              color={i % 3 === 0 ? "#256e5e" : "#176054"}
              transform={
                "translate(" +
                i * 8 +
                " " +
                (293 + i * 3) +
                ") scale(" +
                (1.28 - i * 0.041 + 0.2 * Math.sin(i * 9 + side)) +
                ")"
              }
            />
          ))}
          <path fill="#175e54" d="M0 288Q219 340 390 400H0" />
          <path d="M0 320Q154 337 274 400H0" fill="#104c47" />
        </g>
      ))}
      <rect width="1300" height="330" fill="url(#mist)" />
      <use href="#bird" transform="translate(217 134) rotate(-6) scale(.82)" />
      <use href="#bird" transform="translate(168 111) scale(.62)" />
      <use href="#bird" transform="translate(185 160) scale(.44)" />
      <use href="#bird" transform="translate(1149 98) scale(.6)" />
    </svg>
  );
}
