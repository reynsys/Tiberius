// Tiberius Astrometrics: where the Sun, the Moon and the planets are, worked out on the computer itself.
// Planets: JPL "Keplerian elements for approximate positions of the major planets" (E. M. Standish),
// good for 1800-2050 to well under a degree. Moon: the low-precision series of the Astronomical Almanac.
// Good enough for "where is it and when does it rise", not for pointing a big telescope.
.pragma library

var D2R = Math.PI / 180, R2D = 180 / Math.PI
var AU_KM = 149597870.7
var LIGHT_S_PER_AU = 499.004784
var SYNODIC = 29.530588853

function rev(x) { x = x % 360; return x < 0 ? x + 360 : x }
function julian(ms) { return ms / 86400000 + 2440587.5 }
function centuries(ms) { return (julian(ms) - 2451545.0) / 36525 }
function sind(a) { return Math.sin(a * D2R) }
function cosd(a) { return Math.cos(a * D2R) }

// a [AU], e, I, L, longitude of perihelion, longitude of node [deg], then the same six per century
var ELEMENTS = {
    mercury: [0.38709927, 0.20563593, 7.00497902, 252.25032350, 77.45779628, 48.33076593,
              0.00000037, 0.00001906, -0.00594749, 149472.67411175, 0.16047689, -0.12534081],
    venus:   [0.72333566, 0.00677672, 3.39467605, 181.97909950, 131.60246718, 76.67984255,
              0.00000390, -0.00004107, -0.00078890, 58517.81538729, 0.00268329, -0.27769418],
    earth:   [1.00000261, 0.01671123, -0.00001531, 100.46457166, 102.93768193, 0.0,
              0.00000562, -0.00004392, -0.01294668, 35999.37244981, 0.32327364, 0.0],
    mars:    [1.52371034, 0.09339410, 1.84969142, -4.55343205, -23.94362959, 49.55953891,
              0.00001847, 0.00007882, -0.00813131, 19140.30268499, 0.44441088, -0.29257343],
    jupiter: [5.20288700, 0.04838624, 1.30439695, 34.39644051, 14.72847983, 100.47390909,
              -0.00011607, -0.00013253, -0.00183714, 3034.74612775, 0.21252668, 0.20469106],
    saturn:  [9.53667594, 0.05386179, 2.48599187, 49.95424423, 92.59887831, 113.66242448,
              -0.00125060, -0.00050991, 0.00193609, 1222.49362201, -0.41897216, -0.28867794],
    uranus:  [19.18916464, 0.04725744, 0.77263783, 313.23810451, 170.95427630, 74.01692503,
              -0.00196176, -0.00004397, -0.00242939, 428.48202785, 0.40805281, 0.04240589],
    neptune: [30.06992276, 0.00859048, 1.77004347, -55.12002969, 44.96476227, 131.78422574,
              0.00026291, 0.00005105, 0.00035372, 218.45945325, -0.32241464, -0.00508664]
}
var PLANETS = ["mercury", "venus", "earth", "mars", "jupiter", "saturn", "uranus", "neptune"]
// the rows of the table, in this order
var BODIES = ["sun", "moon", "mercury", "venus", "mars", "jupiter", "saturn", "uranus", "neptune"]

// heliocentric ecliptic position (J2000) in AU
function helio(name, T) {
    var k = ELEMENTS[name]
    var a = k[0] + k[6] * T, e = k[1] + k[7] * T, I = (k[2] + k[8] * T) * D2R
    var L = k[3] + k[9] * T, peri = k[4] + k[10] * T, node = k[5] + k[11] * T
    var w = (peri - node) * D2R, O = node * D2R
    var M = rev(L - peri) * D2R
    if (M > Math.PI) M -= 2 * Math.PI
    var E = M + e * Math.sin(M)
    for (var i = 0; i < 8; i++) E -= (E - e * Math.sin(E) - M) / (1 - e * Math.cos(E))
    var xp = a * (Math.cos(E) - e), yp = a * Math.sqrt(1 - e * e) * Math.sin(E)
    var cw = Math.cos(w), sw = Math.sin(w), cO = Math.cos(O), sO = Math.sin(O), cI = Math.cos(I), sI = Math.sin(I)
    return {
        x: (cw * cO - sw * sO * cI) * xp + (-sw * cO - cw * sO * cI) * yp,
        y: (cw * sO + sw * cO * cI) * xp + (-sw * sO + cw * cO * cI) * yp,
        z: (sw * sI) * xp + (cw * sI) * yp
    }
}

// geocentric Moon, ecliptic of date: longitude, latitude [deg], distance [km], horizontal parallax [deg]
function moonEcl(T) {
    var lon = 218.32 + 481267.881 * T
            + 6.29 * sind(135.0 + 477198.87 * T) - 1.27 * sind(259.3 - 413335.36 * T)
            + 0.66 * sind(235.7 + 890534.22 * T) + 0.21 * sind(269.9 + 954397.74 * T)
            - 0.19 * sind(357.5 + 35999.05 * T) - 0.11 * sind(186.5 + 966404.03 * T)
    var lat = 5.13 * sind(93.3 + 483202.02 * T) + 0.28 * sind(228.2 + 960400.89 * T)
            - 0.28 * sind(318.3 + 6003.15 * T) - 0.17 * sind(217.6 - 407332.21 * T)
    var par = 0.9508 + 0.0518 * cosd(135.0 + 477198.87 * T) + 0.0095 * cosd(259.3 - 413335.36 * T)
            + 0.0078 * cosd(235.7 + 890534.22 * T) + 0.0028 * cosd(269.9 + 954397.74 * T)
    return { lon: rev(lon), lat: lat, km: 6378.14 / Math.sin(par * D2R), par: par }
}

// geocentric position, ecliptic of date: lon, lat [deg], dist [AU], km, parallax [deg]
function geo(name, T) {
    if (name === "moon") {
        var m = moonEcl(T)
        return { lon: m.lon, lat: m.lat, dist: m.km / AU_KM, km: m.km, par: m.par }
    }
    var E = helio("earth", T), x, y, z
    if (name === "sun") { x = -E.x; y = -E.y; z = -E.z }
    else { var P = helio(name, T); x = P.x - E.x; y = P.y - E.y; z = P.z - E.z }
    var r = Math.sqrt(x * x + y * y + z * z)
    // + precession from J2000 to the date, so it matches the Moon and the sky of today
    return { lon: rev(Math.atan2(y, x) * R2D + 1.396971 * T), lat: Math.asin(z / r) * R2D, dist: r, km: r * AU_KM, par: 0 }
}

function equatorial(lon, lat, T) {
    var eps = (23.439291 - 0.0130042 * T) * D2R, l = lon * D2R, b = lat * D2R
    var x = Math.cos(b) * Math.cos(l), y = Math.cos(b) * Math.sin(l), z = Math.sin(b)
    var ye = y * Math.cos(eps) - z * Math.sin(eps), ze = y * Math.sin(eps) + z * Math.cos(eps)
    return { ra: rev(Math.atan2(ye, x) * R2D), dec: Math.asin(ze) * R2D }
}

// local sidereal time [deg]
function lst(ms, lonDeg) {
    var d = julian(ms) - 2451545.0
    return rev(280.46061837 + 360.98564736629 * d + lonDeg)
}

function horizontal(ra, dec, ms, lat, lon) {
    var H = (lst(ms, lon) - ra) * D2R, d = dec * D2R, p = lat * D2R
    var alt = Math.asin(Math.sin(p) * Math.sin(d) + Math.cos(p) * Math.cos(d) * Math.cos(H))
    var az = Math.atan2(Math.sin(H), Math.cos(H) * Math.sin(p) - Math.tan(d) * Math.cos(p)) * R2D + 180
    return { alt: alt * R2D, az: rev(az) }
}

function altitude(name, ms, lat, lon) {
    var T = centuries(ms), g = geo(name, T), q = equatorial(g.lon, g.lat, T)
    var h = horizontal(q.ra, q.dec, ms, lat, lon)
    if (g.par) h.alt -= g.par * Math.cos(h.alt * D2R)     // seen from the ground, not the Earth's centre
    h.g = g
    return h
}

// altitude of the centre at rise and set: refraction (and the Sun's size); the Moon's parallax is already in
function horizonOf(name) { return name === "sun" ? -0.833 : (name === "moon" ? 0.125 : -0.567) }

// the first rise or set within `hours`, sampled every 10 minutes and interpolated
function nextEvent(name, ms, lat, lon, hours) {
    var step = 600000, lim = horizonOf(name)
    var prev = altitude(name, ms, lat, lon).alt - lim
    for (var t = ms + step; t <= ms + hours * 3600000; t += step) {
        var cur = altitude(name, t, lat, lon).alt - lim
        if ((prev < 0) !== (cur < 0)) return { rise: cur > 0, ms: t - step * cur / (cur - prev) }
        prev = cur
    }
    return null
}

// first rise and first set between two times (null when there is none, e.g. far north in summer)
function riseSet(name, from, to, lat, lon) {
    var step = 600000, lim = horizonOf(name), res = { rise: null, set: null }
    var prev = altitude(name, from, lat, lon).alt - lim
    res.upAtStart = prev > 0
    for (var t = from + step; t <= to; t += step) {
        var cur = altitude(name, t, lat, lon).alt - lim
        if ((prev < 0) !== (cur < 0)) {
            var at = t - step * cur / (cur - prev)
            if (cur > 0) { if (res.rise === null) res.rise = at }
            else if (res.set === null) res.set = at
        }
        prev = cur
    }
    return res
}

// angle Moon - Sun along the ecliptic: 0 new, 180 full
function moonSunAngle(ms) {
    var T = centuries(ms)
    return rev(moonEcl(T).lon - geo("sun", T).lon)
}

// next time the Moon - Sun angle passes `target` (0 = new moon, 180 = full moon)
function nextPhase(ms, target) {
    function f(t) { return rev(moonSunAngle(t) - target + 180) - 180 }
    var step = 6 * 3600000, a = ms, fa = f(a)
    for (var i = 0; i < 130; i++) {
        var b = a + step, fb = f(b)
        if (fa < 0 && fb >= 0 && fb - fa < 90) {
            for (var k = 0; k < 30; k++) {
                var mid = (a + b) / 2
                if (f(mid) < 0) a = mid; else b = mid
            }
            return b
        }
        a = b; fa = fb
    }
    return null
}

// everything the widget shows, for one moment and place
function snapshot(ms, lat, lon) {
    var T = centuries(ms)
    var sunH = altitude("sun", ms, lat, lon)
    var dark = sunH.alt < -6
    var out = { ms: ms, lat: lat, lon: lon, lst: lst(ms, lon), sunAlt: sunH.alt, dark: dark, bodies: [], helio: {} }

    for (var i = 0; i < BODIES.length; i++) {
        var name = BODIES[i]
        var h = altitude(name, ms, lat, lon)
        var up = h.alt > horizonOf(name)
        var status
        if (name === "sun") status = up ? "day" : (sunH.alt > -6 ? "twilight" : "night")
        else if (!up) status = "below"
        else if (name === "moon" || dark || (sunH.alt < -3 && (name === "venus" || name === "jupiter")))
            status = (name === "uranus" || name === "neptune") ? "scope" : "visible"
        else status = "daylight"
        out.bodies.push({ id: name, dist: h.g.dist, km: h.g.km, alt: h.alt, az: h.az, up: up, status: status,
                          next: nextEvent(name, ms, lat, lon, 40) })
    }

    for (var j = 0; j < PLANETS.length; j++) {
        var p = helio(PLANETS[j], T)
        out.helio[PLANETS[j]] = rev(Math.atan2(p.y, p.x) * R2D)
    }

    // today's sunrise and sunset (local midnight to midnight)
    var d = new Date(ms)
    var midnight = new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime()
    out.sunToday = riseSet("sun", midnight, midnight + 86400000, lat, lon)

    // Moon phase from the real Sun and Moon
    var m = moonEcl(T), s = geo("sun", T)
    var delta = rev(m.lon - s.lon)
    var elong = Math.acos(Math.cos(m.lat * D2R) * Math.cos(delta * D2R))
    out.moon = { angle: delta, lit: (1 - Math.cos(elong)) / 2, waxing: delta < 180, age: delta / 360 * SYNODIC }
    out.nextFull = nextPhase(ms, 180)
    out.nextNew = nextPhase(ms, 0)
    return out
}
