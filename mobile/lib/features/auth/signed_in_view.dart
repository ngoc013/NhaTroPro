import 'package:flutter/material.dart';
import 'package:get/get.dart';

import 'auth_model.dart';

class SignedInView extends GetView<AuthViewModel> {
  const SignedInView({super.key, required this.role});

  final String role;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(
              role == 'owner' ? 'Trang chủ trọ' : 'Trang người thuê',
              style: const TextStyle(fontSize: 22),
            ),
            const SizedBox(height: 16),
            OutlinedButton(
              onPressed: controller.logout,
              child: const Text('Đăng xuất'),
            ),
          ],
        ),
      ),
    );
  }
}
