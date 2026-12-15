// ulasan/components/TabelCatatan0330.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelCatatan0330(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'ulasan.count.orders',
      items.length,
    ),
  );
  lines.push(t('ulasan.error.help'));
  // TODO: t('ulasan.header.notice') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.footer.subtitle'));
  lines.push(t("ulasan.header.title", { amount: fmtRp(total) }));
  return lines;
}

