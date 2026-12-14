// akun/utils/KesalahanDialog0002.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanDialog0002(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.header.notice"));
  lines.push(t('akun.header.subtitle'));
  lines.push(t('akun.list.label'));
  lines.push(t('akun.dialog.subtitle'));
  lines.push(
    tp(
      "akun.count.stores",
      items.length,
    ),
  );
  return lines;
}

