import 'package:flutter/material.dart';
import 'package:get/get.dart';

import 'auth_view.dart';
import 'auth_model.dart';

const primary = Color(0xFF0F766E);

class AppLogo extends StatelessWidget {
  const AppLogo({super.key, this.size = 56});

  final double size;

  @override
  Widget build(BuildContext context) => Container(
    width: size,
    height: size,
    decoration: BoxDecoration(
      color: const Color(0xFF0D9488),
      borderRadius: BorderRadius.circular(size / 4),
    ),
    child: Icon(Icons.home_work, color: Colors.white, size: size * 0.6),
  );
}

class RoleView extends GetView<AuthViewModel> {
  const RoleView({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Colors.white,
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(20),
          children: [
            const Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                AppLogo(size: 32),
                SizedBox(width: 8),
                Text(
                  'Nhà Trọ Pro',
                  style: TextStyle(fontWeight: FontWeight.bold),
                ),
              ],
            ),
            const SizedBox(height: 16),
            Container(
              height: 140,
              decoration: BoxDecoration(
                borderRadius: BorderRadius.circular(16),
                gradient: const LinearGradient(
                  colors: [Color(0xFFCCFBF1), Color(0xFFFEF3C7)],
                ),
              ),
              child: const Icon(Icons.apartment, size: 80, color: primary),
            ),
            const SizedBox(height: 16),
            const Text(
              'Quản lý nhà trọ dễ dàng',
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
            ),
            const Text(
              'Thu tiền, chốt điện nước và gửi hóa đơn — tất cả trong một ứng dụng.',
            ),
            const SizedBox(height: 16),
            _roleCard(
              'owner',
              Icons.key,
              'Tôi là chủ trọ',
              'Quản lý phòng, hóa đơn, doanh thu',
            ),
            _roleCard(
              'tenant',
              Icons.work_outline,
              'Tôi là người thuê',
              'Nhập mã mời của chủ trọ để xem hóa đơn, báo sự cố\nCần có mã mời từ chủ trọ',
            ),
            const SizedBox(height: 8),
            for (final text in const [
              'Miễn phí cho 10 phòng đầu tiên',
              'Không quảng cáo, dễ dùng cho mọi lứa tuổi',
              'Tự sao lưu, đổi điện thoại không mất dữ liệu',
            ])
              Padding(
                padding: const EdgeInsets.symmetric(vertical: 4),
                child: Row(
                  children: [
                    const Icon(Icons.check, size: 18, color: primary),
                    const SizedBox(width: 8),
                    Expanded(child: Text(text)),
                  ],
                ),
              ),
            const SizedBox(height: 16),
            FilledButton(
              style: FilledButton.styleFrom(
                backgroundColor: primary,
                minimumSize: const Size.fromHeight(50),
              ),
              onPressed: () => Get.to(() => const AuthView()),
              child: const Text('Đăng nhập bằng email'),
            ),
            const SizedBox(height: 8),
            const Text(
              'Tiếp tục là bạn đồng ý với điều khoản sử dụng',
              textAlign: TextAlign.center,
              style: TextStyle(fontSize: 12, color: Colors.grey),
            ),
          ],
        ),
      ),
    );
  }

  Widget _roleCard(String role, IconData icon, String title, String subtitle) {
    return Obx(() {
      final selected = controller.selectedRole.value == role;
      return Card(
        elevation: 0,
        color: selected ? const Color(0xFFF0FDFA) : Colors.white,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(14),
          side: BorderSide(
            color: selected ? primary : Colors.black12,
            width: selected ? 2 : 1,
          ),
        ),
        child: ListTile(
          leading: Icon(icon, color: primary),
          title: Text(
            title,
            style: const TextStyle(fontWeight: FontWeight.bold),
          ),
          subtitle: Text(subtitle),
          trailing: Icon(
            selected ? Icons.radio_button_checked : Icons.radio_button_off,
            color: selected ? primary : Colors.black26,
          ),
          onTap: () => controller.selectedRole.value = role,
        ),
      );
    });
  }
}
