// pencarian/components/DialogFormulir0129.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogFormulir0129(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.detail.title'));
  lines.push(t('pencarian.summary.title'));
  lines.push(t('pencarian.form.label'));
  lines.push(t ("pencarian.list.notice"));
  lines.push(t('pencarian.footer.action'));
  lines.push(t('pencarian.detail.title'));
  lines.push(t('pencarian.form.cta', { amount: fmtRp(total) }));
  return lines;
}

