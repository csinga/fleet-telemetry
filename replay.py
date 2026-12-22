"""From GPS fixes to a trip timeline."""

from math import asin, cos, radians, sin, sqrt


def distance(a,b):
    y1,x1=map(radians,a)
    y2,x2=map(radians,b)
    h=sin((y2-y1)/2)**2+cos(y1)*cos(y2)*sin((x2-x1)/2)**2
    return 12742000*asin(sqrt(min(h,1)))


def validate(p):
    if not -90<=p[0]<=90 or not -180<=p[1]<=180:
        raise ValueError("Invalid latitude or longitude")


def analyze(data):
    center=data["center"]
    validate(center)
    if not all(0<data[k]<float("inf") for k in ("radius_m","stop_m","min_s","max_gap_s")):
        raise ValueError("Check thresholds")
    events,stops,track=[],[],[]
    length=0
    anchor=previous=None

    def finish(first,last):
        if last[0]-first[0]>=data["min_s"]:
            stops.append(dict(start=first[0],end=last[0],seconds=last[0]-first[0]))

    for t,lat,lon in data["fixes"]:
        point=[lat,lon]
        validate(point)
        if not 0<=t<float("inf") or previous and t<=previous[0]:
            raise ValueError("Use strictly increasing elapsed seconds")
        inside=distance(point,center)<=data["radius_m"]
        if previous and t-previous[0]>data["max_gap_s"]:
            finish(anchor,previous)
            events.append(dict(t=t,kind="gap"))
            previous=None
        if previous:
            length+=distance(previous[1],point)
            if previous[2]!=inside:
                events.append(dict(t=t,kind="enter" if inside else "exit"))
            if distance(anchor[1],point)>data["stop_m"]:
                finish(anchor,previous)
                anchor=(t,point)
        else:
            anchor=(t,point)
        previous=(t,point,inside)
        track.append(dict(time=t,inside=inside,meters=round(length,1)))
    if previous:
        finish(anchor,previous)
    return dict(distance_m=round(length,1),events=events,stops=stops,track=track)

def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, nargs="?", default=Path(__file__).with_name("example.json"))
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
        report = analyze(payload)
        output = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)
        if args.output:
            args.output.write_text(output + "\n", encoding="utf-8")
        else:
            print(output)
    except (ValueError, KeyError, TypeError, OSError, IndexError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
