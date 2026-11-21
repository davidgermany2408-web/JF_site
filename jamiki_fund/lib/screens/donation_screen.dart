// ЗАКОММЕНТИРОВАНО: Экран для поддержки проекта деньгами (устарело, проект переключился на волонтеров)
// Этот файл сохранен для истории, но не используется в текущей версии приложения.
//
// import 'package:flutter/material.dart';
// import 'package:provider/provider.dart';
// import '../providers/auth_provider.dart';
// import '../services/donation_service.dart';
// import '../models/project.dart';
// import '../services/project_service.dart';
// import '../widgets/loading_animation.dart';
// import '../utils/currency.dart';
//
// class DonationScreen extends StatefulWidget {
//   final String projectId;
//
//   const DonationScreen({super.key, required this.projectId});
//
//   @override
//   State<DonationScreen> createState() => _DonationScreenState();
// }
//
// class _DonationScreenState extends State<DonationScreen> {
//   final _formKey = GlobalKey<FormState>();
//   final _amountController = TextEditingController();
//   final _donationService = DonationService();
//   final _projectService = ProjectService();
//
//   Project? _project;
//   bool _isLoading = false;
//   bool _isSubmitting = false;
//   String? _errorMessage;
//
//   @override
//   void initState() {
//     super.initState();
//     _loadProject();
//   }
//
//   Future<void> _loadProject() async {
//     setState(() {
//       _isLoading = true;
//       _errorMessage = null;
//     });
//
//     try {
//       final project = await _projectService.getProject(widget.projectId);
//       setState(() {
//         _project = project;
//         _isLoading = false;
//       });
//     } catch (e) {
//       setState(() {
//         _errorMessage = 'Ошибка загрузки проекта: ${e.toString()}';
//         _isLoading = false;
//       });
//     }
//   }
//
//   Future<void> _submitDonation() async {
//     if (!_formKey.currentState!.validate()) {
//       return;
//     }
//
//     final authProvider = Provider.of<AuthProvider>(context, listen: false);
//     if (!authProvider.isAuthenticated) {
//       ScaffoldMessenger.of(context).showSnackBar(
//         const SnackBar(content: Text('Необходимо войти в систему')),
//       );
//       return;
//     }
//
//     final amount = double.tryParse(_amountController.text.replaceAll(',', '.'));
//     if (amount == null || amount <= 0) {
//       ScaffoldMessenger.of(context).showSnackBar(
//         const SnackBar(content: Text('Введите корректную сумму')),
//       );
//       return;
//     }
//
//     setState(() {
//       _isSubmitting = true;
//       _errorMessage = null;
//     });
//
//     try {
//       final user = authProvider.user;
//       if (user == null) {
//         throw Exception('Пользователь не найден');
//       }
//
//       await _donationService.supportProject(
//         projectId: widget.projectId,
//         userId: user.id,
//         amount: amount,
//       );
//
//       if (mounted) {
//         ScaffoldMessenger.of(context).showSnackBar(
//           const SnackBar(
//             content: Text('Спасибо за вашу поддержку!'),
//             backgroundColor: Colors.green,
//           ),
//         );
//         Navigator.of(context).pop(true); // Возвращаем true для обновления данных
//       }
//     } catch (e) {
//       setState(() {
//         _errorMessage = 'Ошибка при отправке доната: ${e.toString()}';
//         _isSubmitting = false;
//       });
//     }
//   }
//
//   @override
//   void dispose() {
//     _amountController.dispose();
//     super.dispose();
//   }
//
//   @override
//   Widget build(BuildContext context) {
//     return Scaffold(
//       appBar: AppBar(
//         title: const Text('Поддержать проект'),
//         backgroundColor: Colors.black,
//         automaticallyImplyLeading: false, // Убираем кнопку назад
//         foregroundColor: Colors.white,
//       ),
//       backgroundColor: Colors.black,
//       body: _isLoading
//           ? const Center(child: LoadingAnimation())
//           : _project == null
//               ? Center(
//                   child: Column(
//                     mainAxisAlignment: MainAxisAlignment.center,
//                     children: [
//                       const Icon(Icons.error_outline, size: 64, color: Color(0xFF33F0FA)),
//                       const SizedBox(height: 16),
//                       Text(
//                         _errorMessage ?? 'Проект не найден',
//                         style: const TextStyle(fontSize: 16, color: Colors.white),
//                         textAlign: TextAlign.center,
//                       ),
//                       const SizedBox(height: 16),
//                       ElevatedButton(
//                         onPressed: _loadProject,
//                         style: ElevatedButton.styleFrom(
//                           backgroundColor: const Color(0xFF33F0FA),
//                           foregroundColor: Colors.white,
//                         ),
//                         child: const Text('Повторить'),
//                       ),
//                     ],
//                   ),
//                 )
//               : SingleChildScrollView(
//                   padding: const EdgeInsets.all(16),
//                   child: Form(
//                     key: _formKey,
//                     child: Column(
//                       crossAxisAlignment: CrossAxisAlignment.stretch,
//                       children: [
//                         // Информация о проекте
//                         Container(
//                           decoration: BoxDecoration(
//                             gradient: const LinearGradient(
//                               colors: [Color(0xFF33F0FA), Color(0xFF003650)],
//                               begin: Alignment.topLeft,
//                               end: Alignment.bottomRight,
//                             ),
//                             borderRadius: BorderRadius.circular(16),
//                             boxShadow: [
//                               BoxShadow(
//                                 color: const Color(0xFF33F0FA).withOpacity(0.3),
//                                 blurRadius: 10,
//                                 spreadRadius: 2,
//                               ),
//                             ],
//                           ),
//                           padding: const EdgeInsets.all(20),
//                           child: Column(
//                             crossAxisAlignment: CrossAxisAlignment.start,
//                             children: [
//                               Text(
//                                 _project!.title,
//                                 style: const TextStyle(
//                                   fontSize: 20,
//                                   fontWeight: FontWeight.bold,
//                                   color: Colors.white,
//                                 ),
//                                 maxLines: 2,
//                                 overflow: TextOverflow.ellipsis,
//                               ),
//                               const SizedBox(height: 16),
//                               Row(
//                                 mainAxisAlignment: MainAxisAlignment.spaceBetween,
//                                 children: [
//                                   Column(
//                                     crossAxisAlignment: CrossAxisAlignment.start,
//                                     children: [
//                                       const Text(
//                                         'Текущая сумма',
//                                         style: TextStyle(
//                                           fontSize: 12,
//                                           color: Colors.white70,
//                                         ),
//                                       ),
//                                       Text(
//                                         formatMoney(_project!.current, _project!.currencyCode, fractionDigits: 2),
//                                         style: const TextStyle(
//                                           fontSize: 18,
//                                           fontWeight: FontWeight.bold,
//                                           color: Colors.white,
//                                         ),
//                                       ),
//                                     ],
//                                   ),
//                                   Column(
//                                     crossAxisAlignment: CrossAxisAlignment.end,
//                                     children: [
//                                       const Text(
//                                         'Цель',
//                                         style: TextStyle(
//                                           fontSize: 12,
//                                           color: Colors.white70,
//                                         ),
//                                       ),
//                                       Text(
//                                         formatMoney(_project!.goal, _project!.currencyCode, fractionDigits: 2),
//                                         style: const TextStyle(
//                                           fontSize: 18,
//                                           fontWeight: FontWeight.bold,
//                                           color: Colors.white,
//                                         ),
//                                       ),
//                                     ],
//                                   ),
//                                 ],
//                               ),
//                               const SizedBox(height: 16),
//                               ClipRRect(
//                                 borderRadius: BorderRadius.circular(8),
//                                 child: LinearProgressIndicator(
//                                   value: (_project!.current / _project!.goal).clamp(0.0, 1.0),
//                                   backgroundColor: Colors.white.withOpacity(0.3),
//                                   valueColor: const AlwaysStoppedAnimation<Color>(Colors.white),
//                                   minHeight: 8,
//                                 ),
//                               ),
//                               const SizedBox(height: 8),
//                               Text(
//                                 '${((_project!.current / _project!.goal) * 100).clamp(0.0, 100.0).toStringAsFixed(1)}% собрано',
//                                 style: const TextStyle(
//                                   fontSize: 12,
//                                   color: Colors.white70,
//                                 ),
//                               ),
//                             ],
//                           ),
//                         ),
//                         const SizedBox(height: 24),
//
//                         // Поле ввода суммы
//                         TextFormField(
//                           controller: _amountController,
//                           decoration: InputDecoration(
//                             labelText: 'Сумма доната',
//                             hintText: 'Введите сумму',
//                             prefixIcon: const Icon(Icons.attach_money, color: Color(0xFF33F0FA)),
//                             suffixText: currencySymbol(_project!.currencyCode),
//                             border: OutlineInputBorder(
//                               borderRadius: BorderRadius.circular(12),
//                               borderSide: const BorderSide(color: Color(0xFF33F0FA)),
//                             ),
//                             enabledBorder: OutlineInputBorder(
//                               borderRadius: BorderRadius.circular(12),
//                               borderSide: const BorderSide(color: Color(0xFF33F0FA), width: 2),
//                             ),
//                             focusedBorder: OutlineInputBorder(
//                               borderRadius: BorderRadius.circular(12),
//                               borderSide: const BorderSide(color: Color(0xFF33F0FA), width: 2),
//                             ),
//                             filled: true,
//                             fillColor: Colors.grey[900],
//                             helperText: 'Минимум: 1, Максимум: 1,000,000',
//                             helperStyle: const TextStyle(color: Colors.grey),
//                             labelStyle: const TextStyle(color: Colors.grey),
//                             hintStyle: const TextStyle(color: Colors.grey),
//                           ),
//                           style: const TextStyle(color: Colors.white),
//                           keyboardType: const TextInputType.numberWithOptions(decimal: true),
//                           validator: (value) {
//                             if (value == null || value.isEmpty) {
//                               return 'Введите сумму';
//                             }
//                             final amount = double.tryParse(value.replaceAll(',', '.'));
//                             if (amount == null || amount <= 0) {
//                               return 'Введите корректную сумму';
//                             }
//                             if (amount < 1) {
//                               return 'Минимальная сумма: 1';
//                             }
//                             if (amount > 1000000) {
//                               return 'Максимальная сумма: 1,000,000';
//                             }
//                             return null;
//                           },
//                         ),
//                         const SizedBox(height: 16),
//
//                         // Быстрые суммы
//                         const Text(
//                           'Быстрый выбор:',
//                           style: TextStyle(
//                             fontSize: 16,
//                             fontWeight: FontWeight.bold,
//                             color: Colors.white,
//                           ),
//                         ),
//                         const SizedBox(height: 12),
//                         Wrap(
//                           spacing: 8,
//                           runSpacing: 8,
//                           children: [100, 500, 1000, 5000].map((amount) {
//                             return InkWell(
//                               onTap: () {
//                                 setState(() {
//                                   _amountController.text = amount.toString();
//                                 });
//                               },
//                               borderRadius: BorderRadius.circular(20),
//                               child: Container(
//                                 padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
//                                 decoration: BoxDecoration(
//                                   gradient: const LinearGradient(
//                                     colors: [Color(0xFF33F0FA), Color(0xFF003650)],
//                                   ),
//                                   borderRadius: BorderRadius.circular(20),
//                                   border: Border.all(
//                                     color: const Color(0xFF33F0FA),
//                                     width: 1,
//                                   ),
//                                 ),
//                                 child: Text(
//                                   formatMoney(amount.toDouble(), _project!.currencyCode, fractionDigits: 0),
//                                   style: const TextStyle(
//                                     color: Colors.white,
//                                     fontWeight: FontWeight.bold,
//                                   ),
//                                 ),
//                               ),
//                             );
//                           }).toList(),
//                         ),
//                         const SizedBox(height: 24),
//
//                         // Сообщение об ошибке
//                         if (_errorMessage != null)
//                           Container(
//                             padding: const EdgeInsets.all(12),
//                             decoration: BoxDecoration(
//                               color: Colors.red[50],
//                               borderRadius: BorderRadius.circular(8),
//                               border: Border.all(color: Colors.red[300]!),
//                             ),
//                             child: Row(
//                               children: [
//                                 Icon(Icons.error_outline, color: Colors.red[700]),
//                                 const SizedBox(width: 8),
//                                 Expanded(
//                                   child: Text(
//                                     _errorMessage!,
//                                     style: TextStyle(color: Colors.red[700]),
//                                   ),
//                                 ),
//                               ],
//                             ),
//                           ),
//                         const SizedBox(height: 16),
//
//                         // Кнопка отправки
//                         Container(
//                           decoration: BoxDecoration(
//                             gradient: const LinearGradient(
//                               colors: [Color(0xFF33F0FA), Color(0xFF003650)],
//                             ),
//                             borderRadius: BorderRadius.circular(12),
//                             boxShadow: [
//                               BoxShadow(
//                                 color: const Color(0xFF33F0FA).withOpacity(0.3),
//                                 blurRadius: 10,
//                                 spreadRadius: 2,
//                               ),
//                             ],
//                           ),
//                           child: ElevatedButton(
//                             onPressed: _isSubmitting ? null : _submitDonation,
//                             style: ElevatedButton.styleFrom(
//                               backgroundColor: Colors.transparent,
//                               shadowColor: Colors.transparent,
//                               foregroundColor: Colors.white,
//                               padding: const EdgeInsets.symmetric(vertical: 16),
//                               shape: RoundedRectangleBorder(
//                                 borderRadius: BorderRadius.circular(12),
//                               ),
//                             ),
//                           child: _isSubmitting
//                               ? const SizedBox(
//                                   height: 20,
//                                   width: 20,
//                                   child: CircularProgressIndicator(
//                                     strokeWidth: 2,
//                                     valueColor: AlwaysStoppedAnimation<Color>(Colors.white),
//                                   ),
//                                 )
//                               : const Text(
//                                   'Поддержать проект',
//                                   style: TextStyle(
//                                     fontSize: 16,
//                                     fontWeight: FontWeight.bold,
//                                 ),
//                               ),
//                           ),
//                         ),
//                         const SizedBox(height: 16),
//
//                         // Информация
//                         Container(
//                           padding: const EdgeInsets.all(12),
//                           decoration: BoxDecoration(
//                             color: const Color(0xFF33F0FA).withOpacity(0.1),
//                             borderRadius: BorderRadius.circular(8),
//                             border: Border.all(
//                               color: const Color(0xFF33F0FA).withOpacity(0.3),
//                               width: 1,
//                             ),
//                           ),
//                           child: Row(
//                             children: [
//                               Icon(Icons.info_outline, color: const Color(0xFF33F0FA)),
//                               const SizedBox(width: 8),
//                               Expanded(
//                                 child: Text(
//                                   'Ваш донат поможет проекту достичь цели',
//                                   style: TextStyle(
//                                     color: Colors.grey[300],
//                                     fontSize: 12,
//                                   ),
//                                 ),
//                               ),
//                             ],
//                           ),
//                         ),
//                       ],
//                     ),
//                   ),
//                 ),
//       );
//   }
// }