import 'package:dio/dio.dart';
import 'package:firebase_auth/firebase_auth.dart';

class AuthRepository {
  AuthRepository() {
    _dio.interceptors.add(
      InterceptorsWrapper(
        onRequest: (options, handler) async {
          final token = await FirebaseAuth.instance.currentUser?.getIdToken();
          if (token != null) options.headers['Authorization'] = 'Bearer $token';
          handler.next(options);
        },
      ),
    );
  }

  final _dio = Dio(
    BaseOptions(
      baseUrl: 'http://10.0.2.2:8000',
      connectTimeout: const Duration(seconds: 10),
      receiveTimeout: const Duration(seconds: 10),
    ),
  );

  Future<String> loadOrRegister(String role) async {
    try {
      final res = await _dio.get('/me');
      return res.data['role'] as String;
    } on DioException catch (e) {
      if (e.response?.statusCode != 404) rethrow;
      final res = await _dio.post(
        '/auth/register',
        data: {
          'role': role,
          'user_name': FirebaseAuth.instance.currentUser?.displayName,
        },
      );
      return res.data['role'] as String;
    }
  }
}
