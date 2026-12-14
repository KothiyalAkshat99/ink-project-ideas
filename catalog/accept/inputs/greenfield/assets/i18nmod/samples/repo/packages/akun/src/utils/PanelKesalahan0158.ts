// akun/utils/PanelKesalahan0158.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelKesalahan0158(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.banner.notice'));
  lines.push(t("akun.header.caption", { amount: fmtRp(total) }));
  lines.push(
    tp(
      'akun.count.items',
      items.length,
    ),
  );
  lines.push(t('akun.error.caption'));
  lines.push(t("akun.summary.title", { amount: fmtRp(total) }));
  lines.push(t('akun.empty.help', { amount: fmtRp(total) }));
  return lines;
}

