import 'package:firebase_auth/firebase_auth.dart';
import 'package:flutter/foundation.dart';
import 'package:google_sign_in/google_sign_in.dart';

class AuthService {
  final _auth = FirebaseAuth.instance;
  bool _ready = false;

  User? get currentUser => _auth.currentUser;

  Future<void> _initGoogle() async {
    if (_ready) return;
    await GoogleSignIn.instance.initialize(
      serverClientId:
          '567646705783-87b5m2ubs5g8nneb93kkff47loj0ah7v.apps.googleusercontent.com',
    );
    _ready = true;
  }

  Future<void> signInWithGoogle() async {
    if (kIsWeb) {
      await _auth.signInWithPopup(GoogleAuthProvider());
      return;
    }
    await _initGoogle();
    final account = await GoogleSignIn.instance.authenticate();
    final idToken = account.authentication.idToken;
    if (idToken == null || idToken.isEmpty) {
      throw StateError('Google không trả về ID token');
    }
    await _auth.signInWithCredential(
      GoogleAuthProvider.credential(idToken: idToken),
    );
  }

  Future<void> signInWithEmail(String email, String password) =>
      _auth.signInWithEmailAndPassword(email: email, password: password);

  Future<void> registerWithEmail(
    String name,
    String email,
    String password,
  ) async {
    final result = await _auth.createUserWithEmailAndPassword(
      email: email,
      password: password,
    );
    await result.user?.updateDisplayName(name);
    await result.user?.sendEmailVerification();
  }

  Future<void> sendVerification() async =>
      _auth.currentUser?.sendEmailVerification();

  Future<void> resetPassword(String email) =>
      _auth.sendPasswordResetEmail(email: email);

  Future<void> signOut() async {
    if (!kIsWeb) {
      await _initGoogle();
      await GoogleSignIn.instance.signOut();
    }
    await _auth.signOut();
  }
}
