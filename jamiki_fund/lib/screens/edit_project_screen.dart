import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../models/project.dart';
import '../providers/auth_provider.dart';
import '../providers/project_provider.dart';
import '../utils/currency.dart';

class EditProjectScreen extends StatefulWidget {
  final Project project;

  const EditProjectScreen({super.key, required this.project});

  @override
  State<EditProjectScreen> createState() => _EditProjectScreenState();
}

class _EditProjectScreenState extends State<EditProjectScreen> {
  final _formKey = GlobalKey<FormState>();
  late final TextEditingController _titleController;
  late final TextEditingController _descriptionController;
  late final TextEditingController _goalController;
  String _category = 'general';
  String _currencyCode = 'USD';
  DateTime? _deadline;
  bool _isSaving = false;

  final List<String> _categories = const [
    'general',
    'technology',
    'art',
    'music',
    'sports',
    'education',
    'health',
    'environment',
  ];

  final Map<String, String> _categoryLabels = const {
    'general': 'Общее',
    'technology': 'Технологии',
    'art': 'Искусство',
    'music': 'Музыка',
    'sports': 'Спорт',
    'education': 'Образование',
    'health': 'Здоровье',
    'environment': 'Экология',
  };

  final Map<String, String> _currencyLabels = const {
    'USD': 'USD (\$)',
    'EUR': 'EUR (€)',
    'RUB': 'RUB (₽)',
    'UZS': 'UZS (сум)',
    'KZT': 'KZT (₸)',
    'GBP': 'GBP (£)',
  };

  @override
  void initState() {
    super.initState();
    _titleController = TextEditingController(text: widget.project.title);
    _descriptionController = TextEditingController(text: widget.project.description);
    _goalController = TextEditingController(text: widget.project.goal.toStringAsFixed(0));
    _category = widget.project.category;
    _currencyCode = widget.project.currencyCode;
    _deadline = widget.project.deadline;
  }

  @override
  void dispose() {
    _titleController.dispose();
    _descriptionController.dispose();
    _goalController.dispose();
    super.dispose();
  }

  bool get _hasDonations => widget.project.current > 0 || widget.project.supportersCount > 0;

  Future<void> _selectDeadline() async {
    final now = DateTime.now();
    final initial = _deadline ?? now.add(const Duration(days: 30));
    final DateTime? picked = await showDatePicker(
      context: context,
      initialDate: initial.isBefore(now) ? now : initial,
      firstDate: now,
      lastDate: now.add(const Duration(days: 365 * 3)),
      helpText: 'Выберите дату окончания сбора средств',
    );
    if (picked == null) return;

    final TimeOfDay? time = await showTimePicker(
      context: context,
      initialTime: TimeOfDay.fromDateTime(_deadline ?? now),
    );

    setState(() {
      _deadline = DateTime(
        picked.year,
        picked.month,
        picked.day,
        time?.hour ?? 23,
        time?.minute ?? 59,
      );
    });
  }

  Future<bool> _confirmRemoderationIfNeeded() async {
    if (!(widget.project.isPublished || widget.project.moderationStatus == 'approved')) {
      return true;
    }

    final result = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Изменить проект?'),
        content: const Text(
          'Проект был одобрен/опубликован. После редактирования он будет снят с публикации и отправлен на повторную модерацию.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: const Text('Отмена'),
          ),
          ElevatedButton(
            onPressed: () => Navigator.pop(context, true),
            child: const Text('Продолжить'),
          ),
        ],
      ),
    );
    return result == true;
  }

  Future<void> _save() async {
    if (!_formKey.currentState!.validate()) return;

    final authProvider = context.read<AuthProvider>();
    if (!authProvider.isAuthenticated || authProvider.token == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Необходима авторизация')),
      );
      return;
    }

    final ok = await _confirmRemoderationIfNeeded();
    if (!ok) return;

    final goal = double.tryParse(_goalController.text.replaceAll(',', '.'));
    if (goal == null || goal <= 0) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Введите корректную сумму цели')),
      );
      return;
    }

    final patch = <String, dynamic>{};

    final newTitle = _titleController.text.trim();
    final newDesc = _descriptionController.text.trim();

    if (newTitle != widget.project.title) patch['title'] = newTitle;
    if (newDesc != widget.project.description) patch['description'] = newDesc;
    if (_category != widget.project.category) patch['category'] = _category;

    if (_deadline?.toIso8601String() != widget.project.deadline?.toIso8601String()) {
      patch['deadline'] = _deadline?.toIso8601String();
    }

    // Эти поля backend запрещает менять после донатов — в UI тоже блокируем
    if (!_hasDonations) {
      if (goal != widget.project.goal) patch['goal'] = goal;
      if (_currencyCode != widget.project.currencyCode) patch['currency_code'] = _currencyCode;
    }

    if (patch.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Нет изменений')),
      );
      return;
    }

    setState(() => _isSaving = true);
    try {
      await context.read<ProjectProvider>().updateProject(widget.project.id, authProvider.token!, patch);
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Проект обновлён')),
      );
      Navigator.pop(context, true);
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Ошибка: $e')),
      );
    } finally {
      if (mounted) setState(() => _isSaving = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final symbol = currencySymbol(_currencyCode);
    final goalLocked = _hasDonations;
    final currencyLocked = _hasDonations;

    return Scaffold(
      appBar: AppBar(
        title: const Text('Редактировать проект'),
      ),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(20),
          child: Form(
            key: _formKey,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                if (_hasDonations)
                  Container(
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: Colors.orange[50],
                      borderRadius: BorderRadius.circular(10),
                      border: Border.all(color: Colors.orange[200]!),
                    ),
                    child: Text(
                      'У проекта уже есть донаты: цель и валюта заблокированы.\n'
                      'Собрано: ${formatMoney(widget.project.current, widget.project.currencyCode, fractionDigits: 0)}',
                      style: TextStyle(color: Colors.orange[900]),
                    ),
                  ),
                const SizedBox(height: 16),
                TextFormField(
                  controller: _titleController,
                  decoration: const InputDecoration(
                    labelText: 'Название проекта',
                    border: OutlineInputBorder(),
                  ),
                  maxLength: 100,
                  validator: (value) {
                    if (value == null || value.trim().isEmpty) return 'Введите название';
                    if (value.trim().length > 100) return 'Название не должно превышать 100 символов';
                    return null;
                  },
                ),
                const SizedBox(height: 12),
                TextFormField(
                  controller: _descriptionController,
                  decoration: const InputDecoration(
                    labelText: 'Описание',
                    border: OutlineInputBorder(),
                  ),
                  maxLines: 6,
                  maxLength: 2000,
                  validator: (value) {
                    if (value == null || value.trim().isEmpty) return 'Введите описание';
                    if (value.trim().length > 2000) return 'Описание не должно превышать 2000 символов';
                    return null;
                  },
                ),
                const SizedBox(height: 12),
                DropdownButtonFormField<String>(
                  value: _currencyCode,
                  decoration: const InputDecoration(
                    labelText: 'Валюта проекта',
                    border: OutlineInputBorder(),
                  ),
                  items: _currencyLabels.entries
                      .map((e) => DropdownMenuItem<String>(value: e.key, child: Text(e.value)))
                      .toList(),
                  onChanged: currencyLocked ? null : (v) => setState(() => _currencyCode = v ?? _currencyCode),
                ),
                const SizedBox(height: 12),
                TextFormField(
                  controller: _goalController,
                  keyboardType: const TextInputType.numberWithOptions(decimal: true),
                  decoration: InputDecoration(
                    labelText: 'Цель сбора',
                    border: const OutlineInputBorder(),
                    suffixText: symbol,
                    helperText: goalLocked ? 'Цель нельзя менять после донатов' : null,
                  ),
                  enabled: !goalLocked,
                  validator: (value) {
                    if (value == null || value.trim().isEmpty) return 'Введите сумму цели';
                    final n = double.tryParse(value.replaceAll(',', '.'));
                    if (n == null || n <= 0) return 'Введите корректную сумму';
                    return null;
                  },
                ),
                const SizedBox(height: 12),
                DropdownButtonFormField<String>(
                  value: _category,
                  decoration: const InputDecoration(
                    labelText: 'Категория',
                    border: OutlineInputBorder(),
                  ),
                  items: _categories
                      .map((c) => DropdownMenuItem<String>(value: c, child: Text(_categoryLabels[c] ?? c)))
                      .toList(),
                  onChanged: (v) => setState(() => _category = v ?? _category),
                ),
                const SizedBox(height: 12),
                InkWell(
                  onTap: _selectDeadline,
                  child: InputDecorator(
                    decoration: const InputDecoration(
                      labelText: 'Дата окончания',
                      border: OutlineInputBorder(),
                      suffixIcon: Icon(Icons.calendar_today),
                    ),
                    child: Text(
                      _deadline != null
                          ? '${_deadline!.day}.${_deadline!.month}.${_deadline!.year} '
                              '${_deadline!.hour}:${_deadline!.minute.toString().padLeft(2, '0')}'
                          : 'Без дедлайна',
                    ),
                  ),
                ),
                const SizedBox(height: 10),
                TextButton(
                  onPressed: () => setState(() => _deadline = null),
                  child: const Text('Убрать дедлайн'),
                ),
                const SizedBox(height: 16),
                ElevatedButton(
                  onPressed: _isSaving ? null : _save,
                  child: _isSaving
                      ? const SizedBox(
                          width: 18,
                          height: 18,
                          child: CircularProgressIndicator(strokeWidth: 2),
                        )
                      : const Text('Сохранить'),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

