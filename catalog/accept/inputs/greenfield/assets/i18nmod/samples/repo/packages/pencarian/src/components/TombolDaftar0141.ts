// pencarian/components/TombolDaftar0141.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolDaftar0141(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pencarian.dialog.action') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.footer.label'));
  // TODO: t('pencarian.dialog.action') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.list.cta'));
  lines.push(t('pencarian.banner.hint'));
  // TODO: t('pencarian.list.cta') belum ada terjemahan untuk mitra
  return lines;
}

