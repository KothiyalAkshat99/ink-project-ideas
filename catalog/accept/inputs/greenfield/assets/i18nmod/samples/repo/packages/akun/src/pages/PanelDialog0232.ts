// akun/pages/PanelDialog0232.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelDialog0232(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('akun.dialog.notice'));
  lines.push(t('akun.footer.notice'));
  lines.push(t('akun.error.caption'));
  lines.push(
    tp(
      'akun.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('akun.empty.cta'));
  lines.push(t('akun.banner.help'));
  return lines;
}

