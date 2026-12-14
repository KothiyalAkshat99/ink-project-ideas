// pencarian/utils/FormulirBantuan0401.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirBantuan0401(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pencarian.count.reviews',
      items.length,
    ),
  );
  lines.push(t("pencarian.dialog.action"));
  lines.push(t("pencarian.list.hint"));
  lines.push(t('pencarian.error.label'));
  lines.push(t('pencarian.form.action'));
  lines.push(t('pencarian.list.title'));
  lines.push(t('pencarian.detail.cta'));
  return lines;
}

