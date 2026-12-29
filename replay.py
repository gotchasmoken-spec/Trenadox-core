from inkcheck import np,Path,report
import sys
def regions(root):
    for r,seg in [('0814','46527'),('0139','w016'),('1667','w029')]:
        with np.load(root/(r+'.npz')) as d:
            yield 'PHerc '+r+' '+seg,d['mask'],d['truth'],d['p'][1],np.load(root/(r+'smooth.npy'))
if __name__=='__main__':
    report(regions(Path(sys.argv[1])),'example')
