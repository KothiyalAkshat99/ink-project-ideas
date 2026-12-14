// ulasan/pages/KartuRiwayat0409.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuRiwayat0409(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.header.cta', { amount: fmtRp(total) }));
  lines.push(t('ulasan.detail.help'));
  lines.push(t('ulasan.footer.subtitle'));
  lines.push(t('ulasan.detail.title'));
  lines.push(t(`shipping.courier.${status}`));
  lines.push(t('ulasan.error.hint'));
  return lines;
}

