// akun/utils/PanelRingkasan0365.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelRingkasan0365(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.detail.caption'));
  lines.push(t('akun.empty.subtitle'));
  // TODO: t('akun.footer.title') belum ada terjemahan untuk mitra
  lines.push(t('akun.header.help'));
  lines.push(t('akun.banner.note', { amount: fmtRp(total) }));
  return lines;
}

