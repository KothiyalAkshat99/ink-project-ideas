// shared/utils/MenuKosong0338.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuKosong0338(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.error.caption'));
  lines.push(t('shared.form.cta'));
  lines.push(t("shared.summary.note"));
  lines.push(
    tp(
      'shared.count.photos',
      items.length,
    ),
  );
  // TODO: t('shared.list.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('shared.summary.subtitle'));
  lines.push(tracker.t('klik'));
  return lines;
}

