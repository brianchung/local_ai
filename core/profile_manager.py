"""Validated profile CRUD with local overrides and recoverable backups."""
import re
import os
import json
import tempfile
from pathlib import Path
from datetime import datetime
from core.selector import discover_profiles

NAME = re.compile(r'[A-Za-z0-9_-]{1,80}/[A-Za-z0-9_-]{1,80}')

class ProfileManager:
    def __init__(self, root):
        self.root=Path(root).resolve()
    def kind(self, kind):
        if kind not in ('rules','formats'): raise ValueError('Invalid library')
        return kind
    def validate(self, name):
        if not isinstance(name,str) or not NAME.fullmatch(name) or name.split('/')[0].lower()=='global':
            raise ValueError('Use category/name; global is protected')
        return name
    def local(self, kind):
        return self.root/'data'/'profiles'/self.kind(kind)
    def safe(self, path):
        if not path.resolve().is_relative_to(self.root): raise ValueError('Unsafe path')
        if any(p.is_symlink() for p in [path,*path.parents] if p!=self.root and p.is_relative_to(self.root)):
            raise ValueError('Symlinks are not supported')
        return path
    def entries(self, kind):
        result={}
        for base in (self.root/self.kind(kind),self.local(kind)):
            self.safe(base)
            if not base.exists(): continue
            for category in sorted(base.iterdir()):
                if category.is_symlink() or not category.is_dir() or category.name.lower()=='global': continue
                for name,path in discover_profiles(category).items():
                    key=category.name+'/'+name
                    if NAME.fullmatch(key) and not path.is_symlink(): result[key]=self.safe(path)
        return {k:v for k,v in result.items() if not self.marker(kind,k).exists()}
    def marker(self,kind,name):
        return self.safe(self.local(kind)/(self.validate(name)+'.deleted'))
    def write(self,path,content):
        self.safe(path)
        path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=path.parent,delete=False) as f:
            tmp=Path(f.name)
            try: f.write(content)
            except BaseException:
                tmp.unlink(missing_ok=True)
                raise
        try: os.replace(tmp,path)
        finally: tmp.unlink(missing_ok=True)
    def backup(self,kind,name,path):
        stamp=datetime.now().strftime('%Y%m%d-%H%M%S-%f')
        self.write(self.root/'backups'/'profiles'/kind/stamp/(name+'.md'),path.read_text(encoding='utf-8'))
    def get(self,kind,name):
        return self.entries(kind)[self.validate(name)].read_text(encoding='utf-8')
    def save(self,kind,name,content,create=False):
        self.validate(name)
        if not isinstance(content,str) or not content.strip() or len(content.encode('utf-8'))>48000: raise ValueError('Content must be 1–48000 UTF-8 bytes')
        old=self.entries(kind).get(name)
        if create and old: raise ValueError('Profile already exists')
        if not create and not old: raise KeyError(name)
        if old: self.backup(kind,name,old)
        self.write(self.local(kind)/(name+'.md'),content)
        self.marker(kind,name).unlink(missing_ok=True)
    def delete(self,kind,name):
        self.validate(name)
        entries=self.entries(kind)
        if len(entries)<=1: raise ValueError('Keep at least one profile')
        self.backup(kind,name,entries[name])
        self.write(self.marker(kind,name),'deleted\n')
