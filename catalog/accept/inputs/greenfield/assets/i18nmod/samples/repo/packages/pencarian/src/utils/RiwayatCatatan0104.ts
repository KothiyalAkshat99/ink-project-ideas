// pencarian/utils/RiwayatCatatan0104.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatCatatan0104(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.dialog.notice'));
  // TODO: t('pencarian.footer.cta') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.error.label'));
  // TODO: t('pencarian.list.hint') belum ada terjemahan untuk mitra
  return lines;
}

