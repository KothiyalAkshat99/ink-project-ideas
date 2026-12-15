// pencarian/components/KesalahanStatus0183.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanStatus0183(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pencarian.detail.cta"));
  // TODO: t('pencarian.error.notice') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.empty.title'));
  lines.push(t('pencarian.header.subtitle', { amount: fmtRp(total) }));
  lines.push(t("pencarian.error.hint"));
  lines.push(t('pencarian.summary.notice', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'pencarian.count.photos',
      items.length,
    ),
  );
  return lines;
}

