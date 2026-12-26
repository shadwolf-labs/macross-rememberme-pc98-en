"""English for disk 4 (INST.EXE copies the system files to disk 1, INST.MSG is its last message). Same places, padded with blanks."""
TEXT = {'このバージョンでは使えません。Ver%s.%s 以上をお使いください。': 'This DOS version will not work. Please use %s.%s or later.', 'ＣＯＭＭＡＮＤ．ＣＯＭを転送中．．．': 'Copying COMMAND.COM...',
        'error:ドライブＢのルートディレクトリに command.com がありません。': 'error: no command.com in the root directory of drive B.', '      もう一度確認してください。': '       Please check again.',
        'システムの組み込みが終了しました。': 'The system has been installed.', 'マニュアルにしたがってディスクをセットし、リセットしてください。': 'Insert the disks as the manual says and reset the machine.',
        'インストールが終了いたしました。': 'Installation is complete.', 'マニュアルにしたがってリセットしてください': 'Please reset as the manual says.'}
def build(ja):
    left = set(TEXT); out = {}
    for n in ('INST.EXE', 'INST.MSG'):
        b = ja('4/' + n)
        for a, t in TEXT.items():
            o = a.encode('cp932')
            if o in b: assert b.count(o) == 1 and len(t) <= len(o), a; b = b.replace(o, t.encode().ljust(len(o))); left.discard(a)
        out[n] = b
    assert not left, left; return out
