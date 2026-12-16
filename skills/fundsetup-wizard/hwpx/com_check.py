"""한글 프로그램(COM)이 있을 때만 쓰는 쪽수·표 수 확인. 파일을 고치지 않는다.

사용: python -X utf8 com_check.py <파일.hwpx> [...]
- 이 도구가 새로 띄운 한글 인스턴스(DispatchEx)만 쓰고, 끝나면 그 인스턴스만 닫는다.
  사용자가 이미 열어 둔 한글 창은 건드리지 않는다.
- 파일마다 열기 결과, 쪽수, 최상위 표 수를 JSON 한 줄로 출력한다.
- 한글 프로그램이나 pywin32가 없으면 「사람이 확인」 안내를 내고 종료코드 3으로 끝난다.
종료코드: 0 모두 열림, 1 열지 못한 파일 있음, 3 한글 COM을 쓸 수 없음.
"""
import json
import os
import subprocess
import sys
import threading
import time

HUMAN = '한글 프로그램 연결(COM)을 쓸 수 없어 쪽수와 표 수를 도구로 확인하지 못했습니다. 한글에서 결과 파일과 양식을 함께 열어 쪽수와 표를 직접 비교하십시오.'


def hwp_pids():
    out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Hwp.exe', '/FO', 'CSV', '/NH'],
                         capture_output=True, text=True, encoding='cp949', errors='ignore').stdout
    pids = set()
    for line in out.splitlines():
        parts = [x.strip('"') for x in line.split('","')]
        if len(parts) > 1 and parts[1].isdigit():
            pids.add(int(parts[1]))
    return pids


def main(paths):
    sys.stdout.reconfigure(encoding='utf-8')
    try:
        import win32com
        win32com.__gen_path__ = os.path.join(os.path.dirname(os.path.abspath(paths[0])), '.gen_py')
        os.makedirs(win32com.__gen_path__, exist_ok=True)
        import win32com.client as wc
    except Exception:
        print(HUMAN)
        return 3
    before = hwp_pids()
    try:
        hwp = wc.DispatchEx('HWPFrame.HwpObject')
    except Exception:
        print(HUMAN)
        return 3
    time.sleep(1)
    new = sorted(hwp_pids() - before)
    own = new[0] if len(new) == 1 else None

    def watchdog():
        print('시간 초과로 멈춥니다. 이 도구가 연 한글 프로그램만 닫고, 사용자가 열어 둔 한글 창은 그대로 둡니다.', flush=True)
        if own:
            subprocess.run(['taskkill', '/PID', str(own), '/F'], capture_output=True)
        os._exit(1)

    timer = threading.Timer(float(os.environ.get('HWPCOM_TIMEOUT', '300')), watchdog)
    timer.daemon = True
    timer.start()
    ok = True
    try:
        try:
            hwp.XHwpWindows.Item(0).Visible = False
        except Exception:
            pass
        hwp.SetMessageBoxMode(0x2FFF1)
        for p in paths:
            r = {'file': p}
            try:
                t = time.time()
                r['open'] = bool(hwp.Open(os.path.abspath(p), 'HWPX', 'forceopen:true'))
                r['open_s'] = round(time.time() - t, 1)
                r['pages'] = hwp.PageCount
                n, c = 0, hwp.HeadCtrl
                while c is not None:
                    n += c.CtrlID == 'tbl'
                    c = c.Next
                r['tables_toplevel'] = n
                hwp.Clear(1)
            except Exception as e:
                r['error'] = repr(e)
            ok &= bool(r.get('open'))
            print(json.dumps(r, ensure_ascii=False), flush=True)
    finally:
        try:
            hwp.Quit()
        except Exception:
            pass
        time.sleep(1.5)
        if own and own in hwp_pids():
            subprocess.run(['taskkill', '/PID', str(own), '/F'], capture_output=True)
        timer.cancel()
        print(json.dumps({'own_pid': own, 'hwp_before': sorted(before), 'hwp_after': sorted(hwp_pids())}), flush=True)
    return 0 if ok else 1


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
