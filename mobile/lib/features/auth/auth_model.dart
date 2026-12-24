import 'package:dio/dio.dart';
import 'package:firebase_auth/firebase_auth.dart';
import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:google_sign_in/google_sign_in.dart';

import '../../data/repositories/auth_repository.dart';
import '../../data/services/auth_service.dart';
import 'role_view.dart';
import 'signed_in_view.dart';

class AuthViewModel extends GetxController {
  AuthViewModel(this._service, this._repository);

  final AuthService _service;
  final AuthRepository _repository;

  final selectedRole = 'owner'.obs;
  final isRegister = false.obs;
  final isLoading = false.obs;

  final nameController = TextEditingController();
  final emailController = TextEditingController();
  final passwordController = TextEditingController();

  String get email => emailController.text.trim();

  Future<void> loginWithGoogle() => _run(() async {
    await _service.signInWithGoogle();
    await _enterApp();
  });

  Future<void> submit() => _run(() async {
    final name = nameController.text.trim();
    final password = passwordController.text;
    if (email.isEmpty ||
        password.isEmpty ||
        (isRegister.value && name.isEmpty)) {
      _notify('Thiếu thông tin', 'Vui lòng nhập đầy đủ');
      return;
    }
    if (isRegister.value) {
      await _service.registerWithEmail(name, email, password);
      await _service.signOut();
      isRegister.value = false;
      passwordController.clear();
      _notify('Kiểm tra email', 'Bấm liên kết xác thực rồi quay lại đăng nhập');
      return;
    }
    await _service.signInWithEmail(email, password);
    if (_service.currentUser?.emailVerified != true) {
      await _service.sendVerification();
      await _service.signOut();
      _notify('Chưa xác thực email', 'Đã gửi lại liên kết xác thực');
      return;
    }
    await _enterApp();
  });

  Future<void> forgotPassword() => _run(() async {
    if (email.isEmpty) {
      _notify('Thiếu email', 'Nhập email trước rồi bấm lại');
      return;
    }
    await _service.resetPassword(email);
    _notify('Đã gửi', 'Nếu email đã đăng ký, hãy kiểm tra hộp thư');
  });

  Future<void> logout() => _run(() async {
    await _service.signOut();
    Get.offAll(() => const RoleView());
  });

  Future<void> _enterApp() async {
    final role = await _repository.loadOrRegister(selectedRole.value);
    passwordController.clear();
    Get.offAll(() => SignedInView(role: role));
  }

  Future<void> _run(Future<void> Function() action) async {
    if (isLoading.value) return;
    isLoading.value = true;
    try {
      await action();
    } on GoogleSignInException catch (e) {
      debugPrint('Google: ${e.code} ${e.description}');
      if (e.code != GoogleSignInExceptionCode.canceled) {
        _notify('Lỗi Google', e.description ?? 'Không đăng nhập được bằng Google');
      }
    } on StateError catch (e) {
      debugPrint('Google: ${e.message}');
      _notify('Lỗi Google', e.message.toString());
    } on FirebaseAuthException catch (e) {
      debugPrint('Auth: ${e.code}');
      _notify('Lỗi', _firebaseMessage(e.code));
    } on DioException catch (e) {
      debugPrint('API: ${e.message} ${e.response?.data}');
      final data = e.response?.data;
      final detail = data is Map ? data['detail'] : null;
      _notify(
        'Lỗi',
        detail is Map ? '${detail['message']}' : 'Không kết nối được máy chủ',
      );
    } catch (e) {
      debugPrint('Error: $e');
      _notify('Lỗi', 'Có lỗi xảy ra, vui lòng thử lại');
    } finally {
      isLoading.value = false;
    }
  }

  String _firebaseMessage(String code) => switch (code) {
    'invalid-credential' ||
    'wrong-password' ||
    'user-not-found' => 'Email hoặc mật khẩu không đúng',
    'email-already-in-use' => 'Email này đã được đăng ký',
    'weak-password' => 'Mật khẩu quá yếu, cần ít nhất 6 ký tự',
    'invalid-email' => 'Email không hợp lệ',
    'network-request-failed' => 'Không có kết nối mạng',
    _ => 'Đăng nhập thất bại, vui lòng thử lại',
  };

  void _notify(String title, String message) => Get.snackbar(title, message);
}
