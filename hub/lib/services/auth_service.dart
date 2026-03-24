import 'dart:io';
import 'package:google_sign_in/google_sign_in.dart';
import 'package:sign_in_with_apple/sign_in_with_apple.dart';

class AuthService {
  final GoogleSignIn _googleSignIn = GoogleSignIn.instance;
  bool _initialized = false;

  Future<void> _ensureInitialized() async {
    if (!_initialized) {
      await _googleSignIn.initialize();
      _initialized = true;
    }
  }

  Future<Map<String, String>?> signInWithGoogle() async {
    try {
      await _ensureInitialized();
      final account = await _googleSignIn.authenticate(scopeHint: ['email']);
      final auth = await account.authentication;
      if (auth.idToken == null) return null;
      return {'provider': 'google', 'id_token': auth.idToken!};
    } catch (e) {
      return null;
    }
  }

  Future<Map<String, String>?> signInWithApple() async {
    try {
      final credential = await SignInWithApple.getAppleIDCredential(
        scopes: [
          AppleIDAuthorizationScopes.email,
          AppleIDAuthorizationScopes.fullName,
        ],
      );
      if (credential.identityToken == null) return null;
      return {'provider': 'apple', 'id_token': credential.identityToken!};
    } catch (e) {
      return null;
    }
  }

  Future<Map<String, String>?> signIn() async {
    if (Platform.isIOS) {
      return await signInWithApple();
    }
    return await signInWithGoogle();
  }

  Future<void> signOut() async {
    await _ensureInitialized();
    await _googleSignIn.signOut();
  }
}
