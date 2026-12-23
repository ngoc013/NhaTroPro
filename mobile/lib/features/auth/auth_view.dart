import 'package:flutter/material.dart';
import 'package:get/get.dart';

import 'auth_model.dart';
import 'role_view.dart';

class AuthView extends GetView<AuthViewModel> {
  const AuthView({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFFF5F7F6),
      appBar: AppBar(backgroundColor: Colors.transparent),
      body: SafeArea(
        child: Obx(() {
          final register = controller.isRegister.value;
          final loading = controller.isLoading.value;
          return ListView(
            padding: const EdgeInsets.all(24),
            children: [
              const Center(child: AppLogo()),
              const SizedBox(height: 16),
              Text(
                register ? 'Đăng ký' : 'Đăng nhập',
                textAlign: TextAlign.center,
                style: const TextStyle(
                  fontSize: 24,
                  fontWeight: FontWeight.bold,
                ),
              ),
              const Text(
                'Dùng email của bạn để tiếp tục',
                textAlign: TextAlign.center,
                style: TextStyle(color: Colors.grey),
              ),
              const SizedBox(height: 24),
              if (register) _field('Họ tên', controller.nameController),
              _field(
                'Email',
                controller.emailController,
                type: TextInputType.emailAddress,
              ),
              _field('Mật khẩu', controller.passwordController, hidden: true),
              if (!register)
                Align(
                  alignment: Alignment.centerRight,
                  child: TextButton(
                    onPressed: loading ? null : controller.forgotPassword,
                    child: const Text('Quên mật khẩu'),
                  ),
                ),
              const SizedBox(height: 8),
              FilledButton(
                style: FilledButton.styleFrom(
                  backgroundColor: primary,
                  minimumSize: const Size.fromHeight(50),
                ),
                onPressed: loading ? null : controller.submit,
                child: Text(
                  loading
                      ? 'Đang xử lý...'
                      : (register ? 'Đăng ký' : 'Đăng nhập'),
                ),
              ),
              const Padding(
                padding: EdgeInsets.all(12),
                child: Text('hoặc', textAlign: TextAlign.center),
              ),
              OutlinedButton(
                style: OutlinedButton.styleFrom(
                  backgroundColor: Colors.white,
                  minimumSize: const Size.fromHeight(50),
                ),
                onPressed: loading ? null : controller.loginWithGoogle,
                child: const Text('Tiếp tục với Google'),
              ),
              TextButton(
                onPressed: loading ? null : controller.isRegister.toggle,
                child: Text(
                  register
                      ? 'Đã có tài khoản? Đăng nhập'
                      : 'Chưa có tài khoản? Đăng ký',
                ),
              ),
            ],
          );
        }),
      ),
    );
  }

  Widget _field(
    String label,
    TextEditingController input, {
    bool hidden = false,
    TextInputType? type,
  }) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: TextField(
        controller: input,
        obscureText: hidden,
        keyboardType: type,
        decoration: InputDecoration(
          labelText: label,
          filled: true,
          fillColor: Colors.white,
          border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
        ),
      ),
    );
  }
}
