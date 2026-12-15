// shared/utils/FormulirDaftar0341.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirDaftar0341(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.form.cta'));
  lines.push(
    tp(
      'shared.count.reviews',
      items.length,
    ),
  );
  lines.push(tracker.t('klik'));
  lines.push(t('shared.form.notice'));
  // TODO: t('shared.dialog.title') belum ada terjemahan untuk mitra
  lines.push(t("shared.list.action", { amount: fmtRp(total) }));
  lines.push(
    tp(
      'shared.count.photos',
      items.length,
    ),
  );
  return lines;
}

