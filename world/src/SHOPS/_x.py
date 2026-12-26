from _ed import ed
ed("labels.py", '''("tol_carrot", "Sliced Carrots", "carrot"''', '''("tol_carrot", "Peas & Carrots", "carrot"''')
ed("produce.py", '''def pile(name, X, sc=1., cut=None):''', '''def pile(name, X, sc=1., cut=None, out=None):''')
ed("produce.py", '''        M_ = X @ Matrix.Translation((x * sc''', '''        if out:      # a piece beside the box below its rim has slipped through the wall; one that hangs far over the edge would have dropped
            Q = mco(k) @ (np.array(Quaternion((qw, qx, qy, qz)).to_matrix()) * s_).T + (x, y, z); a_ = np.abs(Q[:, :2]) - out[:2]
            if ((a_.max(1) > -.004) & (Q[:, 2] < out[2] - .012)).any() or a_.max() > .055: DROP[name] = DROP.get(name, 0) + 1; continue
        M_ = X @ Matrix.Translation((x * sc''')
ed("produce.py", '''MCO = {}''', '''MCO = {}; DROP = {}''')
ed("produce.py", '''cut=cut or (-D_ * s / 2, 9, -9, 0))''', '''cut=cut or (-D_ * s / 2, 9, -9, 0), out=(W_ * s / 2, D_ * s / 2, rim * s))''')
