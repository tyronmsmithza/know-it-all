// Online play for the GitHub / Android version of Know-It-All.
// Connects Live Room, cross-phone Tag and shared question stats to Firebase
// (guest sign-in + Realtime Database). It gives the game the same small
// interface it uses on claude.ai, so the game code doesn't change.
(function () {
  if (window.claude || !window.firebase) return;

  const CFG = {
    apiKey: 'AIzaSyDHCmQQLWoTxcQdKkWXvuICcX8NHXHvO8o',
    authDomain: 'know-it-all-5f931.firebaseapp.com',
    databaseURL: 'https://know-it-all-5f931-default-rtdb.europe-west1.firebasedatabase.app',
    projectId: 'know-it-all-5f931',
    messagingSenderId: '107990738112',
    appId: '1:107990738112:web:565eb97cf63a512a99b925'
  };
  if (!CFG.apiKey || CFG.apiKey.startsWith('__')) return;

  firebase.initializeApp(CFG);
  const auth = firebase.auth();
  const rtdb = firebase.database();
  const STAMP = firebase.database.ServerValue.TIMESTAMP;
  const clean = v => JSON.parse(JSON.stringify(v === undefined ? null : v));

  // ---- documents (Tag games, stats) ----
  const snap = s => ({ id: s.key, exists: s.exists(), data: () => s.val() });
  const db = {
    doc(path) {
      const ref = rtdb.ref(path);
      return {
        get: () => ref.get().then(snap),
        set: d => ref.set(clean(d)),
        onSnapshot(next, err) {
          const cb = s => next(snap(s));
          ref.on('value', cb, e => err && err({ code: 'unavailable', message: String(e) }));
          return () => ref.off('value', cb);
        }
      };
    },
    collection(path) {
      const ref = rtdb.ref(path);
      return {
        get: () => ref.get().then(s => { const docs = []; s.forEach(c => { docs.push(snap(c)); }); return { docs }; })
      };
    }
  };

  // ---- live rooms: rooms/<CODE> = { host, st, at, players: { uid: { name, buzz, pick, at } } } ----
  function joinRoom(code, uid) {
    const ref = rtdb.ref('rooms/' + code);
    let role = null, left = false, peers = [], subscribed = false;
    const handlers = [];
    const build = v => {
      v = v || {};
      const out = [];
      if (v.host && v.st) {
        const st = Object.assign({ nm: {}, sc: {}, locked: [], res: {} }, v.st);
        out.push({ peer: 'h:' + v.host, by: null, isMe: v.host === uid, sameTab: v.host === uid && role === 'h', kind: 'viewer', guest: false, presence: { role: 'h', st }, updatedAt: Date.now() });
      }
      const t = p => (p && p.buzz && p.buzz.t) || 9e15;
      const ps = Object.entries(v.players || {}).sort((a, b) => t(a[1]) - t(b[1]));
      for (const [id, p] of ps) {
        out.push({ peer: id, by: null, isMe: id === uid, sameTab: id === uid && role === 'p', kind: 'viewer', guest: false, presence: Object.assign({ role: 'p' }, p), updatedAt: Date.now() });
      }
      return out;
    };
    const onValue = s => {
      peers = build(s.val());
      const change = { peers, joined: [], left: [], updated: [] };
      handlers.forEach(h => { try { h(change); } catch (e) { console.error(e); } });
    };
    return {
      name: 'kia-' + code.toLowerCase(),
      peers: () => peers,
      connected: () => true,
      onPeers(fn) {
        handlers.push(fn);
        if (!subscribed) { subscribed = true; ref.on('value', onValue); }
        else setTimeout(() => fn({ peers, joined: [], left: [], updated: [] }), 0);
        return () => { const i = handlers.indexOf(fn); if (i >= 0) handlers.splice(i, 1); };
      },
      async presence(patch) {
        if (left) return;
        if (patch.role === 'h' || role === 'h') {
          if (!role) { role = 'h'; await ref.child('host').set(uid); ref.onDisconnect().remove(); }
          if ('st' in patch) await ref.update({ st: clean(patch.st), at: STAMP });
          return;
        }
        if (!role) { role = 'p'; ref.child('players/' + uid).onDisconnect().remove(); }
        const up = {};
        for (const [k, v] of Object.entries(patch)) { if (k !== 'role') up[k] = v == null ? null : clean(v); }
        if (up.buzz) up.buzz = Object.assign({}, up.buzz, { t: STAMP });
        if (up.pick) up.pick = Object.assign({}, up.pick, { t: STAMP });
        up.at = STAMP;
        await ref.child('players/' + uid).update(up);
      },
      on: () => () => {},
      emit: async () => {},
      async leave() {
        if (left) return;
        left = true;
        ref.off('value', onValue);
        try {
          if (role === 'h') { await ref.onDisconnect().cancel(); await ref.remove(); }
          else if (role === 'p') { await ref.child('players/' + uid).onDisconnect().cancel(); await ref.child('players/' + uid).remove(); }
        } catch (e) { /* offline: the server cleans up on disconnect */ }
      }
    };
  }

  // '#kiatest' in the address gives each browser tab its own guest identity (for testing on one computer).
  if (location.hash.includes('kiatest')) auth.setPersistence(firebase.auth.Auth.Persistence.SESSION).catch(() => {});

  const ready = new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error('offline')), 15000);
    auth.onAuthStateChanged(u => { if (u) { clearTimeout(timer); resolve(u); } });
    auth.signInAnonymously().catch(() => {});
  }).then(u => ({
    room: { join: async name => joinRoom(String(name).replace(/^kia-/, '').toUpperCase(), u.uid) },
    db,
    user: { id: async () => u.uid }
  }));
  ready.catch(() => {});
  window.KIA_NET = { ready };
})();
