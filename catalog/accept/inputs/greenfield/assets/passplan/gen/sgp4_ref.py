"""Near-earth SGP4 (WGS-72, AFSPC operations mode), transcribed for truth generation from the published algorithm
(Hoots & Roehrich, Spacetrack Report #3, 1980; Vallado, Crawford, Hujsak & Kelso, "Revisiting Spacetrack Report #3",
AIAA 2006-6753). Deep-space orbits (period >= 225 min) are refused. Stdlib only."""
import math

TWOPI = 2 * math.pi
MU = 398600.8
RE = 6378.135
XKE = 60.0 / math.sqrt(RE ** 3 / MU)
J2, J3, J4 = 0.001082616, -0.00000253881, -0.00000165597
J3OJ2 = J3 / J2
X2O3 = 2.0 / 3.0
VKMPS = RE * XKE / 60.0


class SgpError(Exception):
    def __init__(self, code, msg):
        super().__init__(msg)
        self.code = code


def _fexp(field):
    """TLE implied-decimal exponent field like ' 28098-4' or '-11606-4'"""
    f = field.strip()
    if not f:
        return 0.0
    sign = -1.0 if f[0] == "-" else 1.0
    f = f.lstrip("+-")
    mant, exp = f[:-2], f[-2:]
    return sign * float("0." + mant) * 10 ** int(exp)


def jday(y, mo, d, h, mi, s):
    return (367.0 * y - math.floor(7 * (y + math.floor((mo + 9) / 12.0)) * 0.25) + math.floor(275 * mo / 9.0)
            + d + 1721013.5 + ((s / 60.0 + mi) / 60.0 + h) / 24.0)


def days2mdhms(year, days):
    lmonth = [31, 29 if year % 4 == 0 else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    dayofyr = int(math.floor(days))
    i, inttemp = 1, 0
    while dayofyr > inttemp + lmonth[i - 1] and i < 12:
        inttemp += lmonth[i - 1]
        i += 1
    mon, day = i, dayofyr - inttemp
    temp = (days - dayofyr) * 24.0
    hr = int(math.floor(temp))
    temp = (temp - hr) * 60.0
    minute = int(math.floor(temp))
    sec = (temp - minute) * 60.0
    return mon, day, hr, minute, sec


class Satrec:
    pass


def twoline(l1, l2):
    s = Satrec()
    s.satnum = l1[2:7].strip()
    yy = int(l1[18:20])
    s.epochyr = yy + 2000 if yy < 57 else yy + 1900
    s.epochdays = float(l1[20:32])
    s.ndot = float(l1[33:43])
    s.bstar = _fexp(l1[53:61])
    s.inclo = math.radians(float(l2[8:16]))
    s.nodeo = math.radians(float(l2[17:25]))
    s.ecco = float("0." + l2[26:33].strip())
    s.argpo = math.radians(float(l2[34:42]))
    s.mo = math.radians(float(l2[43:51]))
    s.no_kozai = float(l2[52:63]) / (1440.0 / TWOPI)
    mon, day, hr, mi, sec = days2mdhms(s.epochyr, s.epochdays)
    s.jdsatepoch = jday(s.epochyr, mon, day, hr, mi, sec)
    _init(s, s.jdsatepoch - 2433281.5)
    return s


def _init(s, epoch):
    cosio = math.cos(s.inclo)
    cosio2 = cosio * cosio
    eccsq = s.ecco * s.ecco
    omeosq = 1.0 - eccsq
    rteosq = math.sqrt(omeosq)
    ak = (XKE / s.no_kozai) ** X2O3
    d1 = 0.75 * J2 * (3.0 * cosio2 - 1.0) / (rteosq * omeosq)
    de = d1 / (ak * ak)
    adel = ak * (1.0 - de * de - de * (1.0 / 3.0 + 134.0 * de * de / 81.0))
    de = d1 / (adel * adel)
    s.no = s.no_kozai / (1.0 + de)
    ao = (XKE / s.no) ** X2O3
    sinio = math.sin(s.inclo)
    po = ao * omeosq
    con42 = 1.0 - 5.0 * cosio2
    s.con41 = -con42 - cosio2 - cosio2
    posq = po * po
    rp = ao * (1.0 - s.ecco)
    if TWOPI / s.no >= 225.0:
        raise SgpError(0, "deep-space orbit (period >= 225 min) not supported")
    ss = 78.0 / RE + 1.0
    qzms2t = ((120.0 - 78.0) / RE) ** 4
    s.isimp = 1 if rp < 220.0 / RE + 1.0 else 0
    sfour, qzms24 = ss, qzms2t
    perige = (rp - 1.0) * RE
    if perige < 156.0:
        sfour = perige - 78.0
        if perige < 98.0:
            sfour = 20.0
        qzms24 = ((120.0 - sfour) / RE) ** 4
        sfour = sfour / RE + 1.0
    pinvsq = 1.0 / posq
    tsi = 1.0 / (ao - sfour)
    s.eta = ao * s.ecco * tsi
    etasq = s.eta * s.eta
    eeta = s.ecco * s.eta
    psisq = abs(1.0 - etasq)
    coef = qzms24 * tsi ** 4
    coef1 = coef / psisq ** 3.5
    cc2 = coef1 * s.no * (ao * (1.0 + 1.5 * etasq + eeta * (4.0 + etasq)) + 0.375 * J2 * tsi / psisq * s.con41 *
                          (8.0 + 3.0 * etasq * (8.0 + etasq)))
    s.cc1 = s.bstar * cc2
    cc3 = -2.0 * coef * tsi * J3OJ2 * s.no * sinio / s.ecco if s.ecco > 1.0e-4 else 0.0
    s.x1mth2 = 1.0 - cosio2
    s.cc4 = 2.0 * s.no * coef1 * ao * omeosq * (s.eta * (2.0 + 0.5 * etasq) + s.ecco * (0.5 + 2.0 * etasq) - J2 * tsi /
             (ao * psisq) * (-3.0 * s.con41 * (1.0 - 2.0 * eeta + etasq * (1.5 - 0.5 * eeta)) + 0.75 * s.x1mth2 *
                             (2.0 * etasq - eeta * (1.0 + etasq)) * math.cos(2.0 * s.argpo)))
    s.cc5 = 2.0 * coef1 * ao * omeosq * (1.0 + 2.75 * (etasq + eeta) + eeta * etasq)
    cosio4 = cosio2 * cosio2
    temp1 = 1.5 * J2 * pinvsq * s.no
    temp2 = 0.5 * temp1 * J2 * pinvsq
    temp3 = -0.46875 * J4 * pinvsq * pinvsq * s.no
    s.mdot = s.no + 0.5 * temp1 * rteosq * s.con41 + 0.0625 * temp2 * rteosq * (13.0 - 78.0 * cosio2 + 137.0 * cosio4)
    s.argpdot = (-0.5 * temp1 * con42 + 0.0625 * temp2 * (7.0 - 114.0 * cosio2 + 395.0 * cosio4) +
                 temp3 * (3.0 - 36.0 * cosio2 + 49.0 * cosio4))
    xhdot1 = -temp1 * cosio
    s.nodedot = xhdot1 + (0.5 * temp2 * (4.0 - 19.0 * cosio2) + 2.0 * temp3 * (3.0 - 7.0 * cosio2)) * cosio
    s.omgcof = s.bstar * cc3 * math.cos(s.argpo)
    s.xmcof = -X2O3 * coef * s.bstar / eeta if s.ecco > 1.0e-4 else 0.0
    s.nodecf = 3.5 * omeosq * xhdot1 * s.cc1
    s.t2cof = 1.5 * s.cc1
    den = (1.0 + cosio) if abs(cosio + 1.0) > 1.5e-12 else 1.5e-12
    s.xlcof = -0.25 * J3OJ2 * sinio * (3.0 + 5.0 * cosio) / den
    s.aycof = -0.5 * J3OJ2 * sinio
    s.delmo = (1.0 + s.eta * math.cos(s.mo)) ** 3
    s.sinmao = math.sin(s.mo)
    s.x7thm1 = 7.0 * cosio2 - 1.0
    if s.isimp != 1:
        cc1sq = s.cc1 * s.cc1
        s.d2 = 4.0 * ao * tsi * cc1sq
        temp = s.d2 * tsi * s.cc1 / 3.0
        s.d3 = (17.0 * ao + sfour) * temp
        s.d4 = 0.5 * temp * ao * tsi * (221.0 * ao + 31.0 * sfour) * s.cc1
        s.t3cof = s.d2 + 2.0 * cc1sq
        s.t4cof = 0.25 * (3.0 * s.d3 + s.cc1 * (12.0 * s.d2 + 10.0 * cc1sq))
        s.t5cof = 0.2 * (3.0 * s.d4 + 12.0 * s.cc1 * s.d3 + 6.0 * s.d2 * s.d2 + 15.0 * cc1sq * (2.0 * s.d2 + cc1sq))
    # AFSPC GMST at epoch
    ts70 = epoch - 7305.0
    ds70 = math.floor(ts70 + 1.0e-8)
    tfrac = ts70 - ds70
    c1 = 1.72027916940703639e-2
    s.gsto = math.fmod(1.7321343856509374 + c1 * ds70 + (c1 + TWOPI) * tfrac + ts70 * ts70 * 5.07551419432269442e-15, TWOPI)
    if s.gsto < 0.0:
        s.gsto += TWOPI


def sgp4(s, t):
    """t minutes since epoch -> (r km, v km/s) in TEME"""
    xmdf = s.mo + s.mdot * t
    argpdf = s.argpo + s.argpdot * t
    nodedf = s.nodeo + s.nodedot * t
    argpm, mm = argpdf, xmdf
    t2 = t * t
    nodem = nodedf + s.nodecf * t2
    tempa = 1.0 - s.cc1 * t
    tempe = s.bstar * s.cc4 * t
    templ = s.t2cof * t2
    if s.isimp != 1:
        delomg = s.omgcof * t
        delm = s.xmcof * ((1.0 + s.eta * math.cos(xmdf)) ** 3 - s.delmo)
        temp = delomg + delm
        mm = xmdf + temp
        argpm = argpdf - temp
        t3 = t2 * t
        t4 = t3 * t
        tempa = tempa - s.d2 * t2 - s.d3 * t3 - s.d4 * t4
        tempe = tempe + s.bstar * s.cc5 * (math.sin(mm) - s.sinmao)
        templ = templ + s.t3cof * t3 + t4 * (s.t4cof + t * s.t5cof)
    nm, em, inclm = s.no, s.ecco, s.inclo
    if nm <= 0.0:
        raise SgpError(2, "mean motion <= 0")
    am = (XKE / nm) ** X2O3 * tempa * tempa
    nm = XKE / am ** 1.5
    em = em - tempe
    if em >= 1.0 or em < -0.001:
        raise SgpError(1, "eccentricity out of range")
    if em < 1.0e-6:
        em = 1.0e-6
    mm = mm + s.no * templ
    xlm = mm + argpm + nodem
    nodem = math.fmod(nodem, TWOPI)
    argpm = math.fmod(argpm, TWOPI)
    xlm = math.fmod(xlm, TWOPI)
    mm = math.fmod(xlm - argpm - nodem, TWOPI)
    sinip, cosip = math.sin(inclm), math.cos(inclm)
    ep, xincp, argpp, nodep, mp = em, inclm, argpm, nodem, mm
    axnl = ep * math.cos(argpp)
    temp = 1.0 / (am * (1.0 - ep * ep))
    aynl = ep * math.sin(argpp) + temp * s.aycof
    xl = mp + argpp + nodep + temp * s.xlcof * axnl
    u = math.fmod(xl - nodep, TWOPI)
    eo1, tem5, ktr = u, 9999.9, 1
    while abs(tem5) >= 1.0e-12 and ktr <= 10:
        sineo1, coseo1 = math.sin(eo1), math.cos(eo1)
        tem5 = 1.0 - coseo1 * axnl - sineo1 * aynl
        tem5 = (u - aynl * coseo1 + axnl * sineo1 - eo1) / tem5
        if abs(tem5) >= 0.95:
            tem5 = 0.95 if tem5 > 0.0 else -0.95
        eo1 += tem5
        ktr += 1
    ecose = axnl * coseo1 + aynl * sineo1
    esine = axnl * sineo1 - aynl * coseo1
    el2 = axnl * axnl + aynl * aynl
    pl = am * (1.0 - el2)
    if pl < 0.0:
        raise SgpError(4, "semi-latus rectum < 0")
    rl = am * (1.0 - ecose)
    rdotl = math.sqrt(am) * esine / rl
    rvdotl = math.sqrt(pl) / rl
    betal = math.sqrt(1.0 - el2)
    temp = esine / (1.0 + betal)
    sinu = am / rl * (sineo1 - aynl - axnl * temp)
    cosu = am / rl * (coseo1 - axnl + aynl * temp)
    su = math.atan2(sinu, cosu)
    sin2u = (cosu + cosu) * sinu
    cos2u = 1.0 - 2.0 * sinu * sinu
    temp = 1.0 / pl
    temp1 = 0.5 * J2 * temp
    temp2 = temp1 * temp
    mrt = rl * (1.0 - 1.5 * temp2 * betal * s.con41) + 0.5 * temp1 * s.x1mth2 * cos2u
    su = su - 0.25 * temp2 * s.x7thm1 * sin2u
    xnode = nodep + 1.5 * temp2 * cosip * sin2u
    xinc = xincp + 1.5 * temp2 * cosip * sinip * cos2u
    mvt = rdotl - nm * temp1 * s.x1mth2 * sin2u / XKE
    rvdot = rvdotl + nm * temp1 * (s.x1mth2 * cos2u + 1.5 * s.con41) / XKE
    sinsu, cossu = math.sin(su), math.cos(su)
    snod, cnod = math.sin(xnode), math.cos(xnode)
    sini, cosi = math.sin(xinc), math.cos(xinc)
    xmx, xmy = -snod * cosi, cnod * cosi
    ux, uy, uz = xmx * sinsu + cnod * cossu, xmy * sinsu + snod * cossu, sini * sinsu
    vx, vy, vz = xmx * cossu - cnod * sinsu, xmy * cossu - snod * sinsu, sini * cossu
    r = (mrt * ux * RE, mrt * uy * RE, mrt * uz * RE)
    v = ((mvt * ux + rvdot * vx) * VKMPS, (mvt * uy + rvdot * vy) * VKMPS, (mvt * uz + rvdot * vz) * VKMPS)
    if mrt < 1.0:
        raise SgpError(6, "satellite has decayed")
    return r, v


def gstime(jdut1):
    tut1 = (jdut1 - 2451545.0) / 36525.0
    temp = (-6.2e-6 * tut1 ** 3 + 0.093104 * tut1 * tut1 + (876600.0 * 3600 + 8640184.812866) * tut1 + 67310.54841)
    temp = math.fmod(math.radians(temp) / 240.0, TWOPI)
    return temp + TWOPI if temp < 0.0 else temp
