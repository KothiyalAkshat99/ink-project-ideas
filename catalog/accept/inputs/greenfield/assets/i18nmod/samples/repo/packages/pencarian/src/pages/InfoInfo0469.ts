// pencarian/pages/InfoInfo0469.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoInfo0469(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.header.notice', { amount: fmtRp(total) }));
  lines.push(t('pencarian.footer.note'));
  // TODO: t('pencarian.form.title') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.form.note'));
  lines.push(t('pencarian.banner.cta'));
  return lines;
}

