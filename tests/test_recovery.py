"""Regression cases for late schedules and missing homepage objects."""
from pathlib import Path
import hashlib,sys,tempfile,unittest
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'src'))
from engine import Config,Engine
from ledger import Ledger
from ui_model import task_next,task_state

def feed(ident,created=10,liked=False,author='contact'):
    return dict(id=str(ident),created=created,author=author,own=False,liked=liked,like_flag='1' if liked else '0')

class Reader:
    def __init__(self):self.contacts={'contact':{}};self.rows={};self.snapshots=0
    def get(self,ident):return self.rows.get(ident)
    def refresh_snapshot(self):self.snapshots+=1

class Native:
    def __init__(self):self.models={};self.albums=[];self.homepage=[];self.returned=[]
    def find_models(self,ids,alive):return {ident:self.models[ident] for ident in ids if ident in self.models}
    def refresh(self,cursor='0',alive=lambda:True):self.homepage.append(cursor);return {'feed_ids':[]}
    def refresh_user(self,user,cursor,alive):
        self.albums.append((user,cursor))
        self.models.update({ident:0x10000 for ident in self.returned})
        return {'feed_ids':list(self.returned)}

class Tests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.ledger=Ledger(Path(self.temp.name)/'state.sqlite3')
        self.reader=Reader();self.native=Native()
        self.ledger.baseline('account',[],1)
        self.engine=Engine(self.temp.name,Config(),self.ledger,clock=lambda:100000)
        self.engine.reader=self.reader;self.engine.native=self.native;self.engine.account='account'
    def tearDown(self):self.ledger.close();self.temp.cleanup()
    def record(self,ident,liked=False):
        f=feed(ident,liked=liked);self.reader.rows[f['id']]=f
        self.ledger.record('account',f,'shared display name','pending',detected_at=100,scheduled_at=160)
    def test_global_overdue_post_recovers_from_author_album_without_changing_original_time(self):
        self.record(101);self.native.returned=['101']
        models=self.engine.recover_models(self.engine.pending_rows())
        self.assertEqual(models,{'101':0x10000})
        self.assertEqual(self.native.albums,[('contact','102')]);self.assertEqual(self.native.homepage,[])
        self.assertEqual(self.reader.snapshots,1)
        self.assertEqual(self.ledger.get('account','101')['scheduled_at'],160)
        self.assertEqual(self.ledger.get('account','101')['status'],'pending')
    def test_empty_homepage_does_not_prevent_album_recovery(self):
        self.record(101);self.native.returned=['101']
        self.native.refresh=lambda *args: (_ for _ in ()).throw(AssertionError('Homepage recovery must not be used'))
        self.assertIn('101',self.engine.recover_models(self.engine.pending_rows()))
    def test_failed_album_keeps_plan_and_persists_future_retry(self):
        self.record(101)
        self.assertEqual(self.engine.recover_models(self.engine.pending_rows()),{})
        row=self.ledger.get('account','101')
        self.assertEqual((row['status'],row['scheduled_at'],row['retry_at']),('pending',160,101800))
        self.assertEqual(self.engine.pending_rows(),[])
    def test_author_must_be_resolved_by_identity_not_shared_display_name(self):
        self.record(101);self.reader.contacts={'other':{'remark':'shared display name'}}
        self.assertEqual(self.engine.recover_models(self.engine.pending_rows()),{})
        self.assertEqual(self.native.albums,[]);self.assertEqual(self.native.homepage,[])
    def test_old_pending_does_not_extend_startup_24h_scan_to_older_days(self):
        self.record(101);self.engine.backfill_active=True;self.engine.backfill_cutoff=86400
        self.reader.rows['200']=feed(200,created=90000);self.reader.rows['190']=feed(190,created=80000)
        self.native.refresh=lambda cursor,alive:{'feed_ids':['200','190']}
        self.engine.ledger.watermark('account',['200'])
        self.assertEqual(self.engine.fetch(),['200','190'])
        self.assertTrue(self.engine.fetch_complete)
    def test_one_recovery_round_is_bounded_and_existing_models_stay_usable(self):
        for ident in range(101,107):self.record(ident)
        self.native.models['106']=0x20000
        self.assertEqual(self.engine.recover_models(self.engine.pending_rows())['106'],0x20000)
        self.assertEqual(len(self.native.albums),6)
    def test_already_liked_post_does_not_use_recovery_budget(self):
        self.record(101,liked=True)
        self.assertEqual(self.engine.recover_models(self.engine.pending_rows()),{})
        self.assertEqual(self.native.albums,[])
    def test_cursor_omission_falls_back_to_first_album_page(self):
        self.record(101)
        def album(user,cursor,alive):
            self.native.albums.append((user,cursor))
            if cursor=='0':self.native.models['101']=0x10000;return {'feed_ids':['101']}
            return {'feed_ids':[]}
        self.native.refresh_user=album
        self.assertEqual(self.engine.recover_models(self.engine.pending_rows()),{'101':0x10000})
        self.assertEqual(self.native.albums,[('contact','102'),('contact','0')])
    def test_overdue_ui_explains_queue_without_promising_next_cycle(self):
        self.record(101);row=self.ledger.get('account','101')
        self.assertEqual(task_next(row,100000,running=True),'排队补赞')
        self.assertEqual(task_state(row,100000,running=True),'已到期，排队补赞')
        self.ledger.defer_pending('account','101',99999,'暂未取到原动态')
        self.assertEqual(task_next(self.ledger.get('account','101'),100000,running=True),'排队重试')

if __name__=='__main__':unittest.main()
